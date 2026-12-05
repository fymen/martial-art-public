;;; vector-illustrations.el --- Prefer vector companions for PDF export -*- lexical-binding: t; -*-
(defun martial-art-prefer-vector-illustrations (backend)
  "Use matching SVG/PDF companions for raster links in a LaTeX export copy."
  (when (org-export-derived-backend-p backend 'latex)
    (goto-char (point-min))
    (while (re-search-forward "\\[\\[file:\\([^]\n]+\\.\\(?:jpg\\|jpeg\\|png\\)\\)\\]\\]" nil t)
      (let* ((image (match-string-no-properties 1))
             (stem (file-name-sans-extension image))
             (pdf (concat stem ".pdf")))
        (when (and (file-exists-p (concat stem ".svg")) (file-exists-p pdf))
          (replace-match (concat "[[file:" pdf "]]") t t))))))
(add-hook 'org-export-before-parsing-hook #'martial-art-prefer-vector-illustrations)
