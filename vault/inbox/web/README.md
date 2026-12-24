# inbox/web/

Pages clipped with the Obsidian Web Clipper wait here. Setup and template: `tools/web-clipper/README.md`.

The rule: a clipped file is not edited; only the sentence you write under "My note" is added.

## Processing ("process the inbox")

On "process the inbox" the librarian also handles the files in this folder:

1. The file moves as it is to `raw/web/` (`git mv`; for a file git does not track yet, a plain move). A file that is still here = not processed yet.
2. One line is added to `_index.csv` in `raw/web/` (created on first use with this header): `date,id,title,url,result` (id = the 6 digits at the end of the file name).
3. The content is handled like the notes in `inbox/notes/`: knowledge, idea, decision → a proposal in `inbox/` (the approval gate applies). Tag of a line that enters the wiki: `(source: web YYYY-MM-DD HHMMSS)`.
4. The text of the page is not copied into the wiki; only a short note in your own words goes in.
