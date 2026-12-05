;;; export-epub.el --- Prepare the book for EPUB conversion -*- lexical-binding: t; -*-

(require 'ox-html)
(require 'org-id)

(defconst martial-epub-root
  (file-name-directory
   (directory-file-name (file-name-directory load-file-name))))

(load (expand-file-name "scripts/vector-illustrations.el" martial-epub-root) nil t)

(defun martial-epub-prepare (_backend)
  "Adapt the expanded export copy, leaving the Org sources untouched."
  (org-export-expand-include-keyword)
  ;; Internal links in this repository use id: for CUSTOM_ID properties too.
  ;; Resolve them within the expanded book instead of touching global ID caches.
  (let ((ids (make-hash-table :test #'equal)))
    (org-with-wide-buffer
     (goto-char (point-min))
     (while (re-search-forward "^:\\(?:CUSTOM_ID\\|ID\\):[ \t]+\\([^ \t\n]+\\)" nil t)
       (let ((id (match-string-no-properties 1)))
         (save-excursion
           (org-back-to-heading t)
           (let ((target (or (org-entry-get nil "CUSTOM_ID") id)))
             (unless (org-entry-get nil "CUSTOM_ID")
               (org-entry-put nil "CUSTOM_ID" target))
             (puthash id target ids)))))
     (goto-char (point-min))
     (while (re-search-forward "\\[\\[id:\\([^]\n]+\\)\\]" nil t)
       (let* ((id (match-string-no-properties 1))
              (target (gethash id ids)))
         (unless target (error "Unresolved book reference: %s" id))
         (replace-match (concat "[[#" target "]") t t)))))
  ;; PDF-only blocks hold the cover, signature and reader-service QR codes.
  (goto-char (point-min))
  (let ((case-fold-search t))
    (while (re-search-forward
            "^#\\+begin_export latex[ \t]*\n\\(\\(?:.\\|\n\\)*?\\)\n#\\+end_export[ \t]*$" nil t)
      (let* ((block (match-string-no-properties 1))
             (replacement
              (cond
               ((string-match-p "\\\\begin{titlepage}" block)
                ;; Calibre inserts the rendered title page as its own first page.
                "")
               ((string-match-p "id_douyin" block)
                (concat "#+CAPTION: 抖音\n[[file:content/img/id_douyin.jpg]]\n\n"
                        "#+CAPTION: 微信\n[[file:content/img/id_wechat.jpg]]\n\n"
                        "获取本书最新版请至：[[https://www.buzhengjingquanlun.com][www.buzhengjingquanlun.com]]"))
               ((string-match-p "\\\\begin{flushright}" block)
                "作者：风茂\n\n2026 年 10 月")
               (t ""))))
        (replace-match replacement t t)))))

(let* ((default-directory martial-epub-root)
       (output-dir (file-name-as-directory
                    (expand-file-name (or (pop command-line-args-left)
                                          (error "Output directory required")))))
       (org-export-before-processing-hook '(martial-epub-prepare))
       (org-export-with-broken-links nil)
       (org-html-doctype "html5")
       (org-html-html5-fancy t)
       (org-html-toplevel-hlevel 1)
       (org-html-head-include-default-style nil)
       (org-html-head-include-scripts nil)
       (org-html-postamble nil)
       (org-html-preamble nil)
       (org-export-with-smart-quotes t)
       (org-export-use-babel nil)
       (org-confirm-babel-evaluate t))
  (make-directory output-dir t)
  (find-file (expand-file-name "epub.org" martial-epub-root))
  (let ((html (org-export-as 'html)))
    (with-temp-file (expand-file-name "book.html" output-dir)
      (insert html)))
  ;; The PDF entry points own their covers; head.org only holds shared styles.
  ;; Prefer the phone layout, falling back to A5 only if no phone cover exists.
  (let (cover cover-source)
    (dolist (source '("phone.org" "book.org"))
      (let ((path (expand-file-name source martial-epub-root)))
        (when (and (not cover) (file-readable-p path))
          (with-temp-buffer
            (insert-file-contents path)
            (goto-char (point-min))
            (when (re-search-forward "\\\\begin{titlepage}\\(?:.\\|\n\\)*?\\\\end{titlepage}" nil t)
              (setq cover (match-string-no-properties 0)
                    cover-source source))))))
    (unless cover (error "No book cover found in phone.org or book.org"))
    (message "EPUB cover source: %s" cover-source)
      (with-temp-file (expand-file-name "cover.tex" output-dir)
        (insert "\\documentclass[UTF8]{ctexbook}\n"
                (if (equal cover-source "phone.org")
                    "\\usepackage[papersize={90mm,160mm},margin=9mm]{geometry}\n"
                  "\\usepackage[a5paper,margin=12mm]{geometry}\n")
                "\\usepackage{graphicx}\n"
                "\\usepackage{xcolor}\n"
                "\\setCJKmainfont{Source Han Serif SC}\n"
                "\\setCJKfamilyfont{zhsong}{Source Han Serif SC}\n"
                "\\setCJKfamilyfont{zhfs}{LXGW WenKai}\n"
                "\\begin{document}\n" cover "\n\\end{document}\n")))
  (message "Prepared EPUB HTML and cover in %s" output-dir))
