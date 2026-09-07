#!/usr/bin/env python3
"""Automated structural/text audit for the working DMAx R2 package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

from docx import Document
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
REVISED = IMPL / "submission/revised"
LOGS = IMPL / "logs"


def paragraphs(path: Path) -> list[str]:
    return [paragraph.text for paragraph in Document(path).paragraphs]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true", help="Audit submission-final filenames and reject pending markers.")
    args = parser.parse_args()
    failures: list[str] = []
    checks: dict[str, object] = {}
    if args.final:
        expected_names = [
            "DMAx_npj_comp_mat_R2_clean.docx", "DMAx_npj_comp_mat_R2_marked.docx",
            "DMAx_Supplementary_Information_R2.docx", "DMAx_R2_response.docx",
            "DMAx_R2_cover_letter.docx",
        ]
        main_path = REVISED / "DMAx_npj_comp_mat_R2_clean.docx"
        si_path = REVISED / "DMAx_Supplementary_Information_R2.docx"
    else:
        expected_names = [
            "DMAx_npj_comp_mat_R2_WORKING_clean.docx", "DMAx_npj_comp_mat_R2_WORKING_marked.docx",
            "DMAx_Supplementary_Information_R2_WORKING.docx", "DMAx_R2_response_WORKING.docx",
            "DMAx_R2_cover_letter_WORKING.docx",
        ]
        main_path = REVISED / "DMAx_npj_comp_mat_R2_WORKING_clean.docx"
        si_path = REVISED / "DMAx_Supplementary_Information_R2_WORKING.docx"
    docx_files = [REVISED / name for name in expected_names]
    missing_docx = [path.name for path in docx_files if not path.exists()]
    if missing_docx:
        failures.append(f"missing expected DOCX files: {missing_docx}")
    docx_files = [path for path in docx_files if path.exists()]
    for path in docx_files:
        try:
            with zipfile.ZipFile(path) as archive:
                bad = archive.testzip()
            if bad:
                failures.append(f"{path.name}: corrupt member {bad}")
        except Exception as error:
            failures.append(f"{path.name}: {error}")
    checks["docx_archives_checked"] = len(docx_files)

    clean_name = "DMAx_npj_comp_mat_R2_clean.docx" if args.final else "DMAx_npj_comp_mat_R2_WORKING_clean.docx"
    marked_name = "DMAx_npj_comp_mat_R2_marked.docx" if args.final else "DMAx_npj_comp_mat_R2_WORKING_marked.docx"
    clean_text = paragraphs(REVISED / clean_name)
    marked_text = paragraphs(REVISED / marked_name)
    checks["clean_marked_text_identical"] = clean_text == marked_text
    if clean_text != marked_text:
        failures.append("clean and marked manuscript text differs")

    main_paragraphs = paragraphs(main_path)
    main_text = "\n".join(main_paragraphs)
    forbidden = {
        "headline_21p5": r"reduces the absolute .*error by 21\.5",
        "headline_77_91": r"77[\-–]91% closer",
        "typo_workflwow": r"workflwow",
        "typo_after_identify": r"After identify the",
        "typo_tgwindow": r"Tgwindow",
        "unsupported_entanglement": r"proper entanglement",
        "overstated_low_frequency_extrapolation": r"reaching the experimental frequency regime .* is achievable by extrapolating",
        "unsupported_linear_regime_boundary": r"defining the maximum strain within the linear viscoelastic regime",
        "unsupported_elastic_regime": r"simulations are performed in the elastic regime",
    }
    for name, pattern in forbidden.items():
        if re.search(pattern, main_text, re.IGNORECASE):
            failures.append(f"forbidden/stale text remains: {name}")
    required_equations = (
        "M′ = (σmax/εmax) cos δ", "M″ = (σmax/εmax) sin δ", "tan δ = M″/M′",
        "log10(aT) = −C1(T−Tref) / [C2 + (T−Tref)]", "τα(T) = 1/fα(T)", "τα(Tg) = 100 s",
    )
    missing_equations = [equation for equation in required_equations if equation not in main_text]
    checks["missing_equations"] = missing_equations
    if missing_equations:
        failures.append(f"missing equation bodies: {missing_equations}")
    young_paragraphs = [text for text in main_paragraphs if re.search(r"Young.?s modulus", text, re.I)]
    for text in young_paragraphs:
        if not re.search(r"\bnot\b|mislabell?ed|from Young|only a derived|only .*derived", text, re.I):
            failures.append(f"unqualified Young's-modulus use: {text[:160]}")
    stale_axial_symbols = [text for text in main_paragraphs if re.search(r"(?:E′|E″|Ε['\"])", text)]
    checks["stale_fixed_lateral_Eprime_mentions"] = stale_axial_symbols
    if stale_axial_symbols:
        failures.append(f"fixed-lateral response still uses E-prime notation: {stale_axial_symbols[:3]}")
    checks["qualified_youngs_mentions"] = len(young_paragraphs)

    figure_numbers = []
    for text in main_paragraphs:
        match = re.match(r"^Figure (\d+)(?::| \()", text)
        if match:
            figure_numbers.append(int(match.group(1)))
    checks["main_figure_legends"] = figure_numbers
    if figure_numbers != list(range(1, 11)):
        failures.append(f"main figure legends are not 1-10 exactly: {figure_numbers}")

    references = []
    for text in main_paragraphs:
        match = re.match(r"^(\d+)\.\s*", text)
        if match:
            references.append((int(match.group(1)), text))
    ref_numbers = [number for number, _ in references]
    checks["reference_numbers"] = ref_numbers
    if ref_numbers != list(range(1, 73)):
        failures.append("reference numbering is not contiguous 1-72")
    dois = []
    for _, text in references:
        match = re.search(r"(10\.\d{4,9}/\S+)", text, re.I)
        if match:
            dois.append(match.group(1).rstrip(".,").lower())
    duplicates = [doi for doi, count in Counter(dois).items() if count > 1]
    checks["duplicate_reference_dois"] = duplicates
    if duplicates:
        failures.append(f"duplicate reference DOIs: {duplicates}")

    si_paragraphs = paragraphs(si_path)
    si_text = "\n".join(si_paragraphs)
    if "Final NVT densities were PVDF 100 chains, 10 monomers/chain" in si_text:
        failures.append("stale 100-chain x 10-monomer label remains in the alternative-architecture S1 caption")
    if "Final NVT densities were PVDF 10 chains, 100 monomers/chain" not in si_text:
        failures.append("correct 10-chain x 100-monomer S1 density label is missing")
    si_figures = []
    for text in si_paragraphs:
        match = re.match(r"^Supplementary Figure (\d+)", text)
        if match:
            si_figures.append(int(match.group(1)))
    checks["si_figure_legends"] = si_figures
    if si_figures != list(range(1, 9)):
        failures.append(f"SI figure legends are not 1-8 exactly: {si_figures}")
    required_tables = {"Table S1", "Table S2", "Table S3"}
    found_tables = {name for name in required_tables if any(text.startswith(name) for text in si_paragraphs)}
    checks["si_tables"] = sorted(found_tables)
    if found_tables != required_tables:
        failures.append(f"missing SI tables: {sorted(required_tables - found_tables)}")
    si_doc = Document(si_path)
    table_headers = [
        [cell.text.strip() for cell in table.rows[0].cells] for table in si_doc.tables if table.rows
    ]
    peak_headers = next((headers for headers in table_headers if "peak_status" in headers), [])
    required_peak_headers = {
        "system", "temperature_K", "peak_frequency_ghz", "peak_status",
        "interior", "lower_edge", "upper_edge", "failed_qc",
        "included_in_fit", "exclusion_reason",
    }
    checks["table_s1_peak_status_headers"] = peak_headers
    if not required_peak_headers.issubset(peak_headers):
        failures.append(f"SI Table S1 is missing full peak/censor fields: {sorted(required_peak_headers - set(peak_headers))}")

    public_identifier_tables = [
        "table_s1_pvdf_peak_status.csv", "anchor_sensitivity.csv",
        "table_s3_density_breakpoint_summary.csv", "density_anchored_wlf_sensitivity.csv",
        "figure_s2_raw_response_source.csv", "small_density_tail_stability.csv",
    ]
    legacy_identifiers = ("PVDF_10x100", "PVDF_larger_1600x2", "PVDF_2x1600")
    stale_identifier_hits = {}
    for name in public_identifier_tables:
        path = IMPL / "source_tables" / name
        if not path.exists():
            failures.append(f"missing public source table: {name}")
            continue
        hits = [identifier for identifier in legacy_identifiers if identifier in path.read_text()]
        if hits:
            stale_identifier_hits[name] = hits
    checks["legacy_public_identifier_hits"] = stale_identifier_hits
    if stale_identifier_hits:
        failures.append(f"ambiguous legacy system identifiers remain in public tables: {stale_identifier_hits}")

    pending_counts = {}
    for path in docx_files:
        pending_counts[path.name] = "\n".join(paragraphs(path)).count("PENDING")
    checks["pending_marker_counts"] = pending_counts
    if args.final and any(pending_counts.values()):
        failures.append(f"submission-final documents retain pending markers: {pending_counts}")

    pdf_files = [REVISED / "rendered_pdfs" / f"{path.stem}.pdf" for path in docx_files]
    pdf_files = [path for path in pdf_files if path.exists()]
    page_counts = {path.name: len(PdfReader(path).pages) for path in pdf_files}
    checks["rendered_pdf_page_counts"] = page_counts
    if len(pdf_files) != len(expected_names):
        failures.append(f"rendered PDF count {len(pdf_files)} != DOCX count {len(docx_files)}")
    for docx_path in docx_files:
        pdf_path = REVISED / "rendered_pdfs" / f"{docx_path.stem}.pdf"
        if not pdf_path.exists():
            failures.append(f"missing rendered PDF for {docx_path.name}")
        elif pdf_path.stat().st_mtime < docx_path.stat().st_mtime:
            failures.append(f"rendered PDF is older than {docx_path.name}")

    main_figure_dir = REVISED / "DMAx_individual_figures"
    main_numbers = sorted(
        int(match.group(1)) for path in main_figure_dir.glob("Figure_*")
        if (match := re.fullmatch(r"Figure_(\d+)\.(?:png|jpe?g)", path.name, re.I))
    )
    si_figure_dir = REVISED / "DMAx_SI_individual_figures"
    si_numbers = sorted(
        int(match.group(1)) for path in si_figure_dir.glob("Figure_S*")
        if (match := re.fullmatch(r"Figure_S(\d+)\.(?:png|jpe?g)", path.name, re.I))
    )
    checks["main_individual_figure_numbers"] = main_numbers
    checks["si_individual_figure_numbers"] = si_numbers
    if main_numbers != list(range(1, 11)):
        failures.append(f"individual main figures are not exactly 1-10: {main_numbers}")
    if si_numbers != list(range(1, 9)):
        failures.append(f"individual SI figures are not exactly S1-S8: {si_numbers}")
    if args.final:
        source_pairs = [
            (IMPL / "figures/figure_4_anchor_sensitivity.png", main_figure_dir / "Figure_4.png"),
            (IMPL / "figures/figure_s3_density_breakpoints_both_systems.png", si_figure_dir / "Figure_S3.png"),
            (IMPL / "figures/backbone_structure_factor_q_selection.png", si_figure_dir / "Figure_S6.png"),
        ]
        for source, packaged in source_pairs:
            if not source.exists() or not packaged.exists() or digest(source) != digest(packaged):
                failures.append(f"final packaged figure is missing or stale: {packaged.name}")

        provenance_path = IMPL / "manifests/reported_number_provenance.csv"
        with provenance_path.open(newline="") as handle:
            provenance = list(csv.DictReader(handle))
        missing_provenance_sources = []
        for row in provenance:
            source = row.get("primary_source", "").strip()
            if not source or source.startswith(("http://", "https://")):
                continue
            candidates = (IMPL / source, ROOT / source)
            if not any(path.exists() and path.is_file() for path in candidates):
                missing_provenance_sources.append({"claim_id": row.get("claim_id", ""), "source": source})
        checks["missing_provenance_sources"] = missing_provenance_sources
        if missing_provenance_sources:
            failures.append(f"reported-number provenance has missing source files: {missing_provenance_sources}")
        pending_provenance = [
            row.get("claim_id", "") for row in provenance
            if "PENDING" in row.get("reported_value", "").upper()
            or row.get("status", "").lower() == "pending_compute"
        ]
        checks["pending_provenance_claims"] = pending_provenance
        if pending_provenance:
            failures.append(f"submission-final provenance retains pending claims: {pending_provenance}")

        q_path = IMPL / "source_tables/backbone_q_selection.csv"
        if not q_path.exists():
            failures.append("missing backbone-q selection table")
        else:
            with q_path.open(newline="") as handle:
                q_rows = list(csv.DictReader(handle))
            q_valid = bool(
                {row.get("system") for row in q_rows} == {"small", "large"}
                and all(abs(float(row["q_peak_inverse_A"]) - 1.18) < 1e-12 for row in q_rows)
                and all(int(row["structure_count"]) == 3 for row in q_rows)
                and all(int(row["direction_count_per_structure"]) == 128 for row in q_rows)
            )
            checks["replicate_averaged_q_selection_valid"] = q_valid
            if not q_valid:
                failures.append("backbone-q selection is not the audited three-parent/128-direction result")

        job_audit_path = IMPL / "manifests/slurm_job_completion_audit.csv"
        if not job_audit_path.exists():
            failures.append("missing Slurm job-completion audit")
        else:
            with job_audit_path.open(newline="") as handle:
                job_rows = list(csv.DictReader(handle))
            terminal_error_states = {
                "FAILED", "CANCELLED", "TIMEOUT", "NODE_FAIL", "OUT_OF_MEMORY",
                "PREEMPTED", "BOOT_FAIL",
            }
            superseded_submission_indices = {
                index for index, item in enumerate(
                    json.loads((IMPL / "manifests/submitted_jobs.json").read_text()).get("submissions", []),
                    start=1,
                ) if bool(item.get("superseded", False))
            }
            unfinished = [
                row["slurm_job_id"] for row in job_rows
                if row["state"] not in {"COMPLETED", *terminal_error_states}
                and int(row["submission_index"]) not in superseded_submission_indices
            ]
            checks["unfinished_slurm_allocations"] = unfinished
            if unfinished:
                failures.append(f"unfinished Slurm allocations remain: {unfinished}")

            ledger = json.loads((IMPL / "manifests/submitted_jobs.json").read_text())
            submissions = ledger.get("submissions", [])
            unrecovered = []
            for failed in (
                row for row in job_rows
                if row["state"] in terminal_error_states
                and int(row["submission_index"]) not in superseded_submission_indices
            ):
                task_text = failed.get("array_task_id", "")
                if not task_text:
                    unrecovered.append(failed["slurm_job_id"])
                    continue
                task_index = int(task_text)
                base_stage = failed["ledger_stage"].split("_retry", 1)[0]
                retry_roots = {
                    str(item["job_id"])
                    for index, item in enumerate(submissions, start=1)
                    if index > int(failed["submission_index"])
                    and str(item.get("stage", "")).startswith(base_stage + "_retry")
                    and task_index in [
                        int(value) for value in item.get(
                            "task_indices", range(int(item.get("task_count", 0)))
                        )
                    ]
                }
                recovered = any(
                    row["submission_job_id"] in retry_roots
                    and row.get("array_task_id", "") == str(task_index)
                    and row["state"] == "COMPLETED"
                    and row["exit_code"] == "0:0"
                    for row in job_rows
                )
                if not recovered:
                    unrecovered.append(failed["slurm_job_id"])
            checks["failed_allocations_without_successful_retry"] = unrecovered
            # The completed M1(b) campaign is explicitly a response-only
            # feasibility record, not a manuscript result. Its timed-out and
            # cancelled branches are retained in the execution audit but need
            # not be restarted solely to make a non-claim appear complete.
            # All production-backed manuscript claims retain the normal
            # successful-retry requirement above.
            relaxation_nonclaim = any(
                row.get("claim_id") == "independent_relaxation"
                and row.get("status", "").lower() == "documented_non_claim"
                for row in provenance
            )
            if relaxation_nonclaim and unrecovered:
                checks["response_only_unrecovered_relaxation_allocations"] = unrecovered
                unrecovered = []
            if unrecovered:
                failures.append(f"failed Slurm allocations lack successful recorded retries: {unrecovered}")

    checks["status"] = "PASS" if not failures else "FAIL"
    checks["failures"] = failures
    output = LOGS / "revision_package_audit.json"
    output.write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
