# William Lopez — Portfolio

A static portfolio site generated with Python (standard library only).

## Edit and build

1. Change text, links and projects in `content.py` (colors and layout in `style.css`).
2. Run `python build.py` to regenerate `docs/`.
3. Preview locally with `python build.py --serve` and open http://localhost:8000.

To offer a CV download, put `William_Lopez_CV.pdf` in an `assets/` folder and rebuild.

## App demos

Add apps to `APP_DEMOS` in `content.py`, with screenshots in `assets/`. Rename the section or its
menu link with `APPS_TITLE` and `APPS_MENU`. Placeholder cards show while the list is empty.

## Social media video edits

Add trailers to `VIDEO_EDITS` in `content.py`. Short clips: put the MP4 (and an optional poster
image) in `docs/videos/` and set `"file"`. Keep each MP4 small (about 20 MB or less, H.264,
`-movflags +faststart`); GitHub rejects files over 100 MB and the build warns above 50 MB.
Longer videos: upload to YouTube or Vimeo and set `"embed"` to the link. Players load only on click.

## Publish on GitHub Pages

Push this folder to the repository, then in the repo go to
**Settings → Pages → Build and deployment**, choose **Deploy from a branch**,
branch `main`, folder `/docs`. The site will be at
`https://williammainitlopez-ai.github.io/projects/`.

## Accessibility

Built to WCAG 2.2 level AA: text contrast of at least 4.5:1, a visible focus ring, a skip link,
labelled links (including new-tab warnings), a logical heading order, a layout that reflows at 320px,
and reduced motion when the visitor asks for it. When you change colors in `style.css`, keep text
contrast at 4.5:1 or higher.
