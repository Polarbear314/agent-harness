# Source Type: PDF

## Extraction

```
python3 scripts/wiki.py extract source.pdf
```

This keeps the layout, so most tables and columns stay readable, and marks each page with
`[[page N]]` so you can cite it. It warns about pages with almost no text, which are usually
scans or full-page figures. For a scanned PDF, run `ocrmypdf in.pdf out.pdf` first. OCR makes
mistakes in numbers, so check those against the page image.

Look at important figures and any table that came out scrambled in the PDF itself. If you
cannot, say so on the page instead of guessing.

## What to preserve

- **Numbers and tables verbatim.** A paper's claims live in specific figures (percentages, latencies, sample sizes) — decomposition should preserve these exactly, not round or summarize them away. If a table is central to a section, reproduce it as a markdown table in the corresponding concept file rather than describing it prose-only.
- **Section/subsection structure as a starting point, not a constraint.** Papers often bury one idea across a section and its appendix (e.g. a mechanism in §2 and its extended ablation in an appendix) — it's fine, often better, to put the mechanism and a "see also" pointer to the appendix ablation in the same concept file's cross-links, rather than mirroring the PDF's own section numbering 1:1 into the wiki's directory names.
- **The abstract and conclusion as sources for the root `index.md` summary**, not as their own concept files — they're compressed restatements of content that already has its own files.

## Typical directory shape for a paper

```
kb/
├── index.md
├── concepts/        the core mechanism/method/framework
├── results/         experiments, benchmarks, evaluations
├── related-work/    positioning vs. prior work (often has its own section in the paper)
├── appendix/        implementation details, extended tables, ablations
└── references/      bibliography, grouped by which related-work file cites each entry
```

Adjust names/count to fit — a systems paper might want `architecture/` and `benchmarks/`; a theory paper might want `definitions/` and `proofs/`. Don't force this exact taxonomy onto material it doesn't fit.

## Bibliography handling

Don't make every citation its own file — that's noise, not knowledge. One `references/bibliography.md` grouping citations by which concept/related-work file cites them is normally enough, unless a specific cited work is itself a major subject of comparison (in which case it may deserve its own file in `related-work/`).
