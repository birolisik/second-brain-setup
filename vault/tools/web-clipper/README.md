# Capture with the Obsidian Web Clipper

Takes a page you are reading in the browser into the vault with one click (optional).

The clipped page lands in `inbox/web/` and waits there. How it is processed: `inbox/web/README.md`.

## Setup (once, done by you)

1. Install the **Obsidian Web Clipper** extension in your browser (publisher: Obsidian). Only the official one; do not install a look-alike.
2. Open the extension → gear icon at the top right (Settings) → **General** → under vaults, enter the name of the vault you have open in Obsidian.
3. Settings → **Templates** → open any template → **Import** at the top right → choose `second-brain-clipper.json` from this folder. Dragging the file into the template area works too.
4. The imported `second-brain` template moves to the top of the list. If no trigger matches, the extension uses the top template, so this one becomes the default.

The Obsidian desktop app has to be open while you clip; the extension saves the note through an `obsidian://` link.

## What the template does

- **Folder:** `inbox/web/`.
- **File name:** `YYYY-MM-DD-page-title-HHMMSS.md`. The last 6 digits are the time of clipping and serve as the id in the source tag: `(source: web 2026-01-26 143205)` (format: `engine/rule-details.md` §3).
- **Properties (frontmatter):** `title`, `url`, `site`, `author`, `published` (date of the page), `date` (time of clipping), `bucket` (empty; add a label such as `work | code | personal` if you like).
- **Body:** an empty "My note" heading, the parts you highlighted, then the page text as Markdown. One sentence under "My note" on why you clipped the page makes processing easier.

## Known limits

- The extension picks the main text itself; menus, comments or ads may slip in. If text is selected, only the selection is taken.
- If non-Latin characters or a very long title cause trouble in the file name, adjust `noteNameFormat` in the template.
- Page texts are other people's writing. They stay in the vault as a personal archive; only short notes in your own words go into the wiki.
