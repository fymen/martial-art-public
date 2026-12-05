;;; vector-illustrations.el --- Prefer vector companions for PDF export -*- lexical-binding: t; -*-
(defun martial-art-prefer-vector-illustrations (backend)
  "Use matching SVG/PDF companions for raster links in a LaTeX export copy."
  ;; Org versions differ in how nested INCLUDE paths are rewritten. Normalize
  ;; chapter-local image links in the expanded copy for both HTML and LaTeX.
  (goto-char (point-min))
  (while (re-search-forward "\\[\\[file:\\(?:\\./\\)?img/" nil t)
    (replace-match "[[file:content/img/" t t))
  (when (org-export-derived-backend-p backend 'latex)
    (goto-char (point-min))
    (while (re-search-forward "\\[\\[file:\\([^]\n]+\\.\\(?:jpg\\|jpeg\\|png\\)\\)\\]\\]" nil t)
      (let* ((image (match-string-no-properties 1))
             (stem (file-name-sans-extension image))
             (pdf (concat stem ".pdf")))
        (when (and (file-exists-p (concat stem ".svg")) (file-exists-p pdf))
          (replace-match (concat "[[file:" pdf "]]") t t))))))
(add-hook 'org-export-before-parsing-hook #'martial-art-prefer-vector-illustrations)
