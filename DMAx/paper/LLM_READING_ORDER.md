# Reading order for paper review

This file is for an editor, reviewer, or language model reading the paper
history. Every office document and PDF in `paper/` has an adjacent Markdown
text companion with the same name plus `.md`. Prefer those companions for
searching and text review; use the original DOCX/PDF when checking layout,
tracked changes, equations, tables, or figures.

## Source of truth for the second revision

Read these in order:

1. `02_second_revision_request/reviewer_comments.txt` for the reviewer
   requests.
2. `03_second_revision_final/response_to_reviewer.docx.md` for the
   point-by-point response and the evidence behind every change.
3. `03_second_revision_final/manuscript_clean.docx.md` for the intended final
   manuscript text.
4. `03_second_revision_final/manuscript_marked.docx.md` to inspect the
   changes relative to the first revision.
5. `03_second_revision_final/supplementary_information.docx.md` for the
   supporting methods, tables, and figures.
6. `03_second_revision_final/cover_letter.docx.md` for the submission framing.

The rendered PDF text companions in
`03_second_revision_final/rendered_pdfs/` provide an independent check of the
submitted layout and visible text. `advisor_technical_summary.pdf.md` is a
technical background document, not a journal submission item.

## Evidence and provenance

* `reproducibility/source_tables/` contains the reduced, traceable tables used
  for reported values and figures.
* `reproducibility/manifests/` records simulations, software versions,
  checksums, and reported-number provenance.
* `reproducibility/literature/m4_literature_synthesis.md` explains the
  native-frequency literature comparison.
* `reproducibility/analysis/` preserves the scripts used during the R2 work;
  they retain original NERSC project-layout assumptions.

## Interpretation guardrails

The final manuscript does **not** report a VFT-derived simulated `Tg` because
the exploratory relaxation campaign did not satisfy its prespecified
acceptance criteria. Fixed-lateral axial data are constrained longitudinal
moduli (`M*`), not Young's moduli. Frequency-grid boundary loss maxima are
censored and are not used as resolved alpha-relaxation peaks. These points are
explained in the response, manuscript, and SI and should not be rephrased as
positive predictive-validation claims.
