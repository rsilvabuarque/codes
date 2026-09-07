#!/usr/bin/env python3
"""Build traceable static analyses for the DMAx second revision.

This script intentionally does not infer an alpha peak outside the sampled
frequency range.  Every output number is written to a source CSV before it is
used in a figure or document.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
TABLES = IMPL / "source_tables"
FIGURES = IMPL / "figures"
LITERATURE = IMPL / "literature"
OLD = ROOT / "for_chat_gpt/revision_vF"
RUNS = ROOT / "DMAx2_full_runs"

sys.path.insert(0, str(ROOT / "DMAx2/src"))
from dmax2.analysis.master_curve import assess_frequency_sweep_peaks  # noqa: E402


PVDF_MASTER = OLD / "final_revision_figure_s5_pvdf_master_curve_plotted_data.csv"
PVDF_WLF = OLD / "final_revision_figure_4_szz_vir_wlf_tau100_summary.csv"
PVDF_25GHZ = OLD / "final_revision_figure_3_szz_vir_long.csv"
DENSITY_SWEEP = RUNS / "PVDF_density_inflection_benchmark_20260517/pvdf_density_tg_combined_sweep.csv"
DENSITY_STABILITY = RUNS / "PVDF_density_inflection_benchmark_20260517/pvdf_density_trace_tail_stability.csv"
DENSITY_SMALL_ROOT = RUNS / "PVDF_density_inflection_benchmark_20260517/PVDF_10x100_density_inflection_comparison"
PDMS_MASTER = RUNS / (
    "PDMS_11mer_100chain_20260511_tension_method/"
    "07_tension_high_temperature_master_curve_10GHz_500GHz/dma_summary.csv"
)


SYSTEM_LABEL = {
    "PVDF_10x100": "100 chains × 10 monomers",
    "PVDF_2x1600": "2 chains × 1600 monomers",
    "PVDF_larger_1600x2": "2 chains × 1600 monomers",
    "PVDF_100chains_10monomers": "100 chains × 10 monomers",
    "PVDF_2chains_1600monomers": "2 chains × 1600 monomers",
}
PUBLIC_STRUCTURE_ID = {
    "PVDF_10x100": "PVDF_100chains_10monomers",
    "PVDF_2x1600": "PVDF_2chains_1600monomers",
    "PVDF_larger_1600x2": "PVDF_2chains_1600monomers",
}


def ensure_dirs() -> None:
    for path in (TABLES, FIGURES, LITERATURE):
        path.mkdir(parents=True, exist_ok=True)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_peak_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    data = pd.read_csv(PVDF_MASTER)
    frames: list[pd.DataFrame] = []
    for key, group in data.groupby("structure", sort=False):
        assessed = assess_frequency_sweep_peaks(
            group,
            metric="loss_modulus_MPa",
            status_col="status",
            accepted_statuses=("scratch_refit", "ok"),
        )
        public_key = PUBLIC_STRUCTURE_ID.get(str(key), str(key))
        assessed.insert(0, "system", SYSTEM_LABEL.get(public_key, public_key))
        assessed.insert(0, "structure", public_key)
        assessed["temperature_C"] = assessed["temperature_K"] - 273.15
        assessed["sampled_frequency_min_ghz"] = float(group["frequency_ghz"].min())
        assessed["sampled_frequency_max_ghz"] = float(group["frequency_ghz"].max())
        frames.append(assessed)
    pvdf = pd.concat(frames, ignore_index=True)
    order = [
        "structure", "system", "temperature_K", "temperature_C",
        "sampled_frequency_min_ghz", "sampled_frequency_max_ghz",
        "peak_frequency_ghz", "peak_value", "peak_status", "interior",
        "lower_edge", "upper_edge", "failed_qc", "included_in_fit",
        "exclusion_reason", "n_points_total", "n_points_qc", "metric",
    ]
    pvdf = pvdf[order]
    pvdf.to_csv(TABLES / "table_s1_pvdf_peak_status.csv", index=False)

    pdms_raw = pd.read_csv(PDMS_MASTER)
    pdms_raw = pdms_raw[
        pdms_raw["mode"].eq("tension_nvt_z_fixed_lateral")
        & pdms_raw["signal"].eq("szz_vir_MPa")
        & pdms_raw["parser"].eq("lockin")
    ].copy()
    pdms = assess_frequency_sweep_peaks(
        pdms_raw,
        accepted_statuses=("ok", "large_2omega"),
    )
    pdms.insert(0, "system", "PDMS, 11 chains × 100 monomers")
    pdms["temperature_C"] = pdms["temperature_K"] - 273.15
    pdms["source_qc_rule"] = "status is ok or large_2omega; low_r2/low_snr excluded"
    pdms.to_csv(TABLES / "pdms_peak_status.csv", index=False)
    return pvdf, pdms


def wlf_log10_shift(temperature_k: float, reference_k: float, c1: float, c2: float) -> float:
    delta = temperature_k - reference_k
    return -c1 * delta / (c2 + delta)


def solve_wlf_temperature(log10_shift: float, reference_k: float, c1: float, c2: float) -> float:
    return reference_k - log10_shift * c2 / (c1 + log10_shift)


def build_anchor_sensitivity() -> pd.DataFrame:
    raw = pd.read_csv(PVDF_MASTER)
    models = [
        ("Tg reference", 17.44, 51.6, 0.0, "submitted"),
        ("Tg + 50 K reference", 8.86, 101.6, 50.0, "corrected original WLF convention"),
        ("Tg + 43 K reference", 8.86, 101.6, 43.0, "legacy submitted convention; transparency only"),
    ]
    conventions = [
        ("f=1/tau", 1.0 / 100.0),
        ("f=1/(2pi*tau)", 1.0 / (2.0 * math.pi * 100.0)),
    ]
    rows: list[dict] = []
    for structure, group in raw.groupby("structure", sort=False):
        peak = group.loc[group["loss_modulus_MPa"].idxmax()]
        for model, c1, c2, ref_offset, role in models:
            for anchor_delta_c in (-20.0, 0.0, 20.0):
                anchor_k = 238.15 + anchor_delta_c
                reference_k = anchor_k + ref_offset
                reduced_hz = float(peak["frequency_ghz"]) * 1.0e9 * 10.0 ** wlf_log10_shift(
                    float(peak["temperature_K"]), reference_k, c1, c2
                )
                for convention, target_hz in conventions:
                    needed = math.log10(reduced_hz / target_hz)
                    output_k = solve_wlf_temperature(needed, reference_k, c1, c2)
                    rows.append(
                        {
                            "structure": PUBLIC_STRUCTURE_ID.get(str(structure), str(structure)),
                            "system": SYSTEM_LABEL.get(PUBLIC_STRUCTURE_ID.get(str(structure), str(structure)), str(structure)),
                            "model": model,
                            "model_role": role,
                            "C1": c1,
                            "C2_K": c2,
                            "reference_offset_from_anchor_K": ref_offset,
                            "input_anchor_delta_C": anchor_delta_c,
                            "input_anchor_K": anchor_k,
                            "input_anchor_C": anchor_k - 273.15,
                            "source_peak_temperature_K": float(peak["temperature_K"]),
                            "source_peak_frequency_GHz": float(peak["frequency_ghz"]),
                            "source_peak_at_upper_edge": bool(
                                np.isclose(float(peak["frequency_ghz"]), float(group["frequency_ghz"].max()))
                            ),
                            "alpha_peak_reduced_frequency_Hz": reduced_hz,
                            "relaxation_frequency_convention": convention,
                            "target_frequency_Hz": target_hz,
                            "output_temperature_K": output_k,
                            "output_temperature_C": output_k - 273.15,
                        }
                    )
    result = pd.DataFrame(rows)
    slopes = (
        result.groupby(["structure", "model", "relaxation_frequency_convention"], as_index=False)
        .apply(
            lambda d: pd.Series(
                {
                    "input_vs_output_slope": np.polyfit(d["input_anchor_C"], d["output_temperature_C"], 1)[0],
                    "output_span_for_40C_input_C": d["output_temperature_C"].max() - d["output_temperature_C"].min(),
                }
            ),
            include_groups=False,
        )
        .reset_index(drop=True)
    )
    result = result.merge(slopes, on=["structure", "model", "relaxation_frequency_convention"], how="left")
    result.to_csv(TABLES / "anchor_sensitivity.csv", index=False)
    return result


def build_phase_table() -> pd.DataFrame:
    data = pd.read_csv(PVDF_25GHZ)
    target = data[np.isclose(data["temperature_K"], 297.124)].copy()
    rows: list[dict] = []
    for system, group in target.groupby("system", sort=False):
        values = group.set_index("metric")["raw_value"]
        errors = group.set_index("metric")["error_sem"]
        m_storage = float(values["storage_modulus_MPa"])
        m_loss = float(values["loss_modulus_MPa"])
        tan_delta = float(values["tan_delta"])
        tan_sem = float(errors["tan_delta"])
        if m_storage <= 0:
            raise ValueError("The reviewer-requested arctan(M''/M') phase requires positive M'.")
        phase = math.degrees(math.atan(m_loss / m_storage))
        phase_sem = math.degrees(tan_sem / (1.0 + tan_delta**2))
        rows.append(
            {
                "system": system,
                "temperature_K": 297.124,
                "temperature_C": 297.124 - 273.15,
                "frequency_GHz": 25.0,
                "observable": "complex constrained longitudinal modulus M*=sigma_zz*/epsilon_zz",
                "M_storage_MPa": m_storage,
                "M_loss_MPa": m_loss,
                "tan_delta": tan_delta,
                "tan_delta_sem_n5": tan_sem,
                "phase_deg": phase,
                "phase_sem_deg_n5": phase_sem,
                "n_replicates_for_sem": int(group["error_replicates"].max()),
                "phase_definition": "arctan(M_double_prime/M_prime)",
                "source_table": str(PVDF_25GHZ.relative_to(ROOT)),
            }
        )
    result = pd.DataFrame(rows)
    result.to_csv(TABLES / "room_temperature_25ghz_phase.csv", index=False)
    return result


def build_tensor_table() -> pd.DataFrame:
    sources = {
        "100 chains × 10 monomers": RUNS / "PVDF_10x100_20260516/06_tension_glass_transition_25GHz/dma_summary.csv",
        "2 chains × 1600 monomers": RUNS / "PVDF_larger_2chain_20260520_OPLSAA_tension/06_tension_glass_transition_25GHz/dma_summary.csv",
    }
    rows: list[dict] = []
    for system, path in sources.items():
        data = pd.read_csv(path)
        data = data[
            data["parser"].eq("lockin")
            & data["signal"].isin(["szz_vir_MPa", "sdev_MPa"])
        ].copy()
        for temperature, group in data.groupby("temperature_K"):
            by_signal = group.set_index("signal")
            if not {"szz_vir_MPa", "sdev_MPa"}.issubset(by_signal.index):
                continue
            m = complex(
                float(by_signal.loc["szz_vir_MPa", "storage_modulus_MPa"]),
                float(by_signal.loc["szz_vir_MPa", "loss_modulus_MPa"]),
            )
            d = complex(
                float(by_signal.loc["sdev_MPa", "storage_modulus_MPa"]),
                float(by_signal.loc["sdev_MPa", "loss_modulus_MPa"]),
            )
            g = d / 2.0
            k = m - 2.0 * d / 3.0
            e = 9.0 * k * g / (3.0 * k + g)
            rows.append(
                {
                    "system": system,
                    "temperature_K": float(temperature),
                    "frequency_GHz": float(group["frequency_ghz"].iloc[0]),
                    "M_storage_MPa": m.real,
                    "M_loss_MPa": m.imag,
                    "D_storage_MPa": d.real,
                    "D_loss_MPa": d.imag,
                    "G_storage_MPa": g.real,
                    "G_loss_MPa": g.imag,
                    "K_storage_MPa": k.real,
                    "K_loss_MPa": k.imag,
                    "E_storage_MPa_if_isotropic": e.real,
                    "E_loss_MPa_if_isotropic": e.imag,
                    "isotropy_assumption_required_for_E": True,
                    "source_file": str(path.relative_to(ROOT)),
                }
            )
    result = pd.DataFrame(rows)
    result.to_csv(TABLES / "complex_modulus_tensor_reanalysis.csv", index=False)
    return result


def piecewise_details(data: pd.DataFrame) -> dict[str, float | int | bool]:
    d = data[["temperature_K", "density_g_cm3"]].dropna().sort_values("temperature_K")
    t = d["temperature_K"].to_numpy(float)
    y = 1.0 / d["density_g_cm3"].to_numpy(float)
    best = None
    for split in range(3, len(t) - 3):
        low = np.polyfit(t[:split], y[:split], 1)
        high = np.polyfit(t[split:], y[split:], 1)
        pred_low = np.polyval(low, t[:split])
        pred_high = np.polyval(high, t[split:])
        sse = float(np.sum((y[:split] - pred_low) ** 2) + np.sum((y[split:] - pred_high) ** 2))
        if best is None or sse < best[0]:
            best = (sse, split, low, high, pred_low, pred_high)
    assert best is not None
    sse, split, low, high, pred_low, pred_high = best
    tg = float((high[1] - low[1]) / (low[0] - high[0]))
    r2_low = 1.0 - float(np.sum((y[:split] - pred_low) ** 2)) / float(np.sum((y[:split] - y[:split].mean()) ** 2))
    r2_high = 1.0 - float(np.sum((y[split:] - pred_high) ** 2)) / float(np.sum((y[split:] - y[split:].mean()) ** 2))
    return {
        "tg_K": tg,
        "tg_C": tg - 273.15,
        "sse": sse,
        "split_index": split,
        "break_grid_temperature_K": float(t[split]),
        "low_branch_points": split,
        "high_branch_points": len(t) - split,
        "low_slope_specific_volume_per_K": float(low[0]),
        "high_slope_specific_volume_per_K": float(high[0]),
        "low_r2": r2_low,
        "high_r2": r2_high,
        "breakpoint_interior": bool(t.min() < tg < t.max()),
    }


def moving_block_mean(values: np.ndarray, rng: np.random.Generator, block: int = 10) -> float:
    n = len(values)
    starts = rng.integers(0, n, size=math.ceil(n / block))
    sample = np.concatenate([values[(start + np.arange(block)) % n] for start in starts])[:n]
    return float(sample.mean())


def build_density_bootstrap(n_bootstrap: int = 2000) -> tuple[pd.DataFrame, pd.DataFrame]:
    sweep = pd.read_csv(DENSITY_SWEEP)
    sweep = sweep[sweep["architecture"].eq("PVDF_10x100")].copy().sort_values("temperature_K")
    fit = piecewise_details(sweep)
    traces: list[tuple[float, np.ndarray]] = []
    for row in sweep.itertuples(index=False):
        token = f"{row.temperature_K:.3f}".replace(".", "p")
        path = DENSITY_SMALL_ROOT / f"temperatures/T_{token}K/density_trace.dat"
        trace = pd.read_csv(path, sep=r"\s+", comment="#", header=None)
        values = trace.iloc[len(trace) // 2 :, 3].to_numpy(float)
        traces.append((float(row.temperature_K), values))

    rng = np.random.default_rng(20260824)
    boot_rows: list[dict] = []
    for replicate in range(1, n_bootstrap + 1):
        sampled = pd.DataFrame(
            {
                "temperature_K": [t for t, _ in traces],
                "density_g_cm3": [moving_block_mean(values, rng) for _, values in traces],
            }
        )
        detail = piecewise_details(sampled)
        boot_rows.append({"bootstrap_replicate": replicate, **detail})
    boot = pd.DataFrame(boot_rows)
    finite = boot[np.isfinite(boot["tg_K"])]
    ci_low, ci_high = np.percentile(finite["tg_K"], [2.5, 97.5])

    stability = pd.read_csv(DENSITY_STABILITY)
    stability = stability[stability["architecture"].eq("PVDF_10x100")].copy()
    stability["architecture"] = "PVDF_100chains_10monomers"
    summary = pd.DataFrame(
        [
            {
                "architecture": "PVDF_100chains_10monomers",
                **fit,
                "bootstrap_method": "within-temperature circular moving-block bootstrap of last 50% of trace",
                "bootstrap_block_samples": 10,
                "bootstrap_replicates": n_bootstrap,
                "bootstrap_ci95_low_K": ci_low,
                "bootstrap_ci95_high_K": ci_high,
                "bootstrap_ci95_width_K": ci_high - ci_low,
                "fraction_bootstrap_tg_in_sampled_window": float(finite["breakpoint_interior"].mean()),
                "median_tail_half_abs_relative_drift_pct": float(stability["tail_half_abs_rel_drift_pct"].median()),
                "max_tail_half_abs_relative_drift_pct": float(stability["tail_half_abs_rel_drift_pct"].max()),
                "accept_ci_width_lt_25K": bool(ci_high - ci_low < 25.0),
                "accept_both_branches_supported": bool(fit["low_branch_points"] >= 3 and fit["high_branch_points"] >= 3),
                "accept_breakpoint_interior": bool(fit["breakpoint_interior"]),
                "accepted_density_anchor": bool(
                    ci_high - ci_low < 25.0
                    and fit["low_branch_points"] >= 3
                    and fit["high_branch_points"] >= 3
                    and fit["breakpoint_interior"]
                ),
            }
        ]
    )
    boot.to_csv(TABLES / "small_density_breakpoint_bootstrap_replicates.csv", index=False)
    summary_path = TABLES / "table_s3_density_breakpoint_summary.csv"
    if summary_path.exists():
        existing = pd.read_csv(summary_path)
        large = existing[existing["architecture"].eq("PVDF_2chains_1600monomers")]
        if len(large):
            summary = pd.concat([summary, large], ignore_index=True, sort=False)
    summary.to_csv(summary_path, index=False)
    stability.to_csv(TABLES / "small_density_tail_stability.csv", index=False)
    return summary, boot


def build_literature_table() -> pd.DataFrame:
    rows = [
        ("Wang et al.", 1981, "10.1002/pol.1981.180190604", "Brillouin light scattering", "mechanical longitudinal response", "GHz", "unstretched and uniaxially stretched semicrystalline PVDF film", "Unstretched-film response treated as isotropic; drawing produces strong directional changes."),
        ("Wang et al.", 1987, "10.1002/polb.1987.090250302", "temperature-dependent Brillouin light scattering", "elastic constants", "GHz", "unstretched/stretched PVDF and PVDF-PMMA blends", "Elastic constants and their temperature dependence vary with orientation and amorphous matrix."),
        ("Sato et al.", 2010, "10.1021/nn100519h", "Brillouin light scattering", "longitudinal acoustic velocity; M=rho*cL^2", "6–40 GHz", "bulk/AAO-confined semicrystalline alpha-PVDF and melt", "At 20 C, cL=2480 m/s and rho=1900 kg/m3 imply M=11.69 GPa; at 180 C, cL=1220 m/s and rho=1490 kg/m3 imply M=2.22 GPa."),
        ("Zhou et al.", 2025, "10.1002/anie.202503497", "forced Brillouin scattering", "longitudinal sound velocity and C11", "order of 10 GHz", "standard semicrystalline PVDF included in a comparative polymer panel", "A contemporary high-frequency longitudinal comparison that places high-crystallinity PVDF in the high-C11 group; no equivalent complex phase or amorphous-PVDF value is reported in the article text."),
        ("Osaki", 1995, "10.1002/polb.1995.090330417", "microwave dielectric spectroscopy", "dielectric constant and loss", "4–13 GHz", "oriented semicrystalline PVDF films", "Dielectric loss and anisotropy decrease with frequency; observable is not a mechanical modulus."),
        ("Osaki", 1996, "10.1295/polymj.28.323", "temperature-dependent microwave dielectric spectroscopy", "dielectric loss", "4 GHz", "uniaxially stretched PVDF film, 30–102 C", "Loss rises sharply with temperature as the dielectric alpha process shifts; ageing/orientation matter."),
        ("Kulek et al.", 2002, "10.1016/S0304-3886(02)00059-1", "coaxial dielectric spectroscopy", "dielectric absorption and electromechanical resonances", "1 MHz–1 GHz", "poled and annealed PVDF-type foils", "Absorption/resonance positions depend strongly on poling and annealing; not interchangeable with longitudinal mechanical loss."),
        ("Tuncer et al.", 2005, "10.1016/j.jnoncrysol.2005.03.055", "broadband dielectric spectroscopy", "distribution of dielectric relaxation times", "sub-Hz–MHz source spectra", "alpha-phase semicrystalline PVDF", "Separates amorphous and crystalline relaxation contributions; terminology differs across literatures."),
        ("Mijovic et al.", 1997, "10.1021/ma961774w", "dielectric spectroscopy", "dipole reorientation and morphology-resolved relaxation", "wide temperature/frequency range; limits not stated in abstract", "pure PVDF and PVDF/PMMA blends with crystalline, interphase, and liquid-like amorphous regions", "In pure PVDF, amorphous-interphase and liquid-like amorphous dynamics are dielectrically indistinguishable and form one non-Arrhenius mechanism; blend results are not neat-PVDF numerical targets."),
        ("Sy and Mijovic", 2000, "10.1021/ma9907035", "broadband dielectric relaxation spectroscopy", "reorientational dynamics of amorphous and crystalline PVDF segments", "11 decades", "wholly amorphous, crystalline, and crystallizing PVDF/PMMA blends", "Separates alpha_a, alpha_m, and alpha_c processes and demonstrates confinement-dependent crossover; composition prevents direct numerical use for neat amorphous PVDF."),
        ("Jiang et al.", 2017, "10.1016/j.cap.2016.10.011", "broadband dielectric spectroscopy", "Cole-Cole/Havriliak-Negami relaxation processes", "20 Hz–5 MHz", "hot-pressed semicrystalline PVDF film, 20–200 C", "Separates amorphous-segment, crystalline, and charge-hopping/interphase contributions and reports non-single thermally activated behavior; it is an intermediate-frequency morphology check."),
        ("Sencadas et al.", 2012, "10.1140/epje/i2012-12041-x", "dynamic mechanical and dielectric spectroscopy", "mechanical/dielectric segmental relaxation", "Hz-range experiments", "unstretched/stretched semicrystalline PVDF", "The amorphous main process is called beta in this convention; stretching reshapes strength and spectrum."),
        ("Kaszynska et al.", 2012, "10.1007/s00289-011-0660-3", "dielectric, mechanical, and proton-NMR spectroscopy", "segmental relaxation time", "1 Hz–1 MHz mechanical/dielectric; 90 MHz NMR", "hot-pressed semicrystalline PVDF film and PVDF powder", "Technique-specific relaxation times show the same non-Arrhenius trend and fit one VFT law; the samples remain semicrystalline and the observables are projections of segmental dynamics, not identical responses."),
        ("Singh et al.", 2006, "10.1016/j.polymer.2006.06.023", "dielectric spectroscopy", "conductivity and dielectric loss", "0.1 kHz–10 MHz", "solution-grown and uniaxially stretched PVDF, 77–400 K", "Maps alpha_c, alpha_a and beta dielectric processes and processing dependence."),
        ("Guney", 2005, "10.1002/polb.20591", "ultrasonic pulse methods", "complex longitudinal/transverse elastic constants", "2 MHz", "PVDF, -20–100 C", "Longitudinal loss has one reported peak at 42 C; transverse response has peaks at 28, 60 and 94 C."),
        ("Kwan et al.", 1975, "10.1016/0032-3861(75)90003-8", "pulse echo-overlap/height", "velocity and attenuation", "10 MHz", "PVDF and two fluoropolymers, 170–300 K", "Velocity-slope discontinuities coincide with sharp attenuation increases."),
        ("Bloomfield et al.", 2000, "10.1109/58.883528", "acoustic transmission/reflection", "velocity and attenuation", "0.5–12 MHz", "commercial PVDF and P(VDF/TrFE) films", "Provides MHz acoustic scale; morphology and transducer-film processing limit direct comparison."),
        ("Ciocci Brazzano et al.", 2013, "10.1016/j.polymertesting.2013.07.004", "broadband dielectric spectroscopy", "dielectric relaxation", "10 Hz–10 MHz", "commercial stretched/poled PVDF films, free and clamped, 278–308 K", "A dielectric peak above 100 kHz follows Arrhenius behavior; clamping separates electromechanical contributions but does not make the loss a longitudinal modulus."),
        ("Mori et al.", 2015, "10.1016/j.molstruc.2014.12.004", "terahertz time-domain spectroscopy", "complex dielectric response, phonons, broad relaxation", "0.2–6 THz", "semicrystalline form-II PVDF", "Extends the frequency ladder above DMAx; crystalline phonons and a broad amorphous-fraction feature prevent direct mechanical-phase comparison."),
    ]
    columns = ["citation", "year", "doi", "method", "observable", "frequency_range", "sample", "comparison_use_and_limit"]
    result = pd.DataFrame(rows, columns=columns)
    result["doi_url"] = "https://doi.org/" + result["doi"]
    result["comparison_class"] = [
        "direct_longitudinal_mechanical" if citation in {"Wang et al.", "Sato et al.", "Zhou et al.", "Guney", "Kwan et al.", "Bloomfield et al."}
        else "segmental_dielectric_or_mixed"
        for citation in result["citation"]
    ]
    result["like_for_like_with_DMAx_Mstar"] = result["comparison_class"].eq("direct_longitudinal_mechanical")
    result.to_csv(TABLES / "table_s2_native_frequency_literature.csv", index=False)

    memo = [
        "# M4 native-frequency literature synthesis",
        "",
        "## Comparison hierarchy",
        "",
        "1. Compare the simulated constrained longitudinal modulus M* directly with longitudinal BLS/ultrasonic observables or with rho*cL^2 when density and longitudinal velocity are reported.",
        "2. Compare CF2 orientational relaxation with dielectric loss only as a segmental-dynamics check; dielectric loss, acoustic attenuation, and M'' are not numerically interchangeable.",
        "3. Treat stretching, poling, annealing, crystallinity, confinement, temperature, and propagation direction as explicit comparison axes.",
        "4. Use conventional low-frequency DMA only to establish relaxation nomenclature and morphology trends, not as a native-frequency numerical target.",
        "",
        "## Direct longitudinal mechanical evidence",
        "",
        "[Wang, Cavanaugh, and Hagashigaki (1981)](https://doi.org/10.1002/pol.1981.180190604) used Brillouin scattering on unstretched and uniaxially stretched PVDF films. The unstretched film supports an approximately isotropic longitudinal comparison, whereas drawing produces strong directional changes. This is the clearest early warning that a single PVDF modulus cannot be transferred across orientation states.",
        "",
        "[Wang, Liu, and Li (1987)](https://doi.org/10.1002/polb.1987.090250302) extended temperature-dependent BLS to oriented PVDF and PVDF/PMMA blends. The reported elastic response varies with orientation and with the amorphous/blend environment, so it supports a trend comparison but not a unique amorphous-PVDF target.",
        "",
        "[Sato et al. (2010)](https://doi.org/10.1021/nn100519h) provide the closest GHz numerical rung. Their cL=2480 m/s and rho=1900 kg/m3 for semicrystalline alpha-PVDF at 20 C give M=rho*cL^2=11.69 GPa. Their molten-PVDF values at 180 C (1220 m/s and 1490 kg/m3) give 2.22 GPa. The solid value has the wrong morphology for the amorphous DMAx cells; the melt value is morphologically closer but far hotter. The two points are therefore useful bounds, not pass/fail validation targets.",
        "",
        "[Zhou et al. (2025)](https://doi.org/10.1002/anie.202503497) used forced Brillouin scattering at frequencies of order 10 GHz and included standard semicrystalline PVDF in a comparative polymer panel. The study places highly crystalline PVDF in the high-C11 group and independently reinforces the morphology dependence of a longitudinal comparison. It does not report an equivalent amorphous complex phase or a directly transferable 25 GHz M* value.",
        "",
        "[Guney (2005)](https://doi.org/10.1002/polb.20591) measured complex longitudinal and transverse elastic response at 2 MHz from -20 to 100 C and reported a longitudinal loss maximum near 42 C. This supplies an intermediate-frequency mechanical rung and demonstrates that mode choice changes the loss spectrum.",
        "",
        "[Kwan, Chen, and Choy (1975)](https://doi.org/10.1016/0032-3861(75)90003-8) measured velocity and attenuation at 10 MHz over roughly 170-300 K. Slope changes in velocity accompany attenuation increases, providing a temperature-trend comparison but not a 25 GHz phase angle.",
        "",
        "[Bloomfield, Lo, and Lewin (2000)](https://doi.org/10.1109/58.883528) report 0.5-12 MHz velocity and attenuation for commercial PVDF and P(VDF/TrFE) films used in transducers. These data extend the acoustic ladder, with unavoidable film-processing and copolymer caveats.",
        "",
        "## Dielectric and segmental-dynamics evidence",
        "",
        "[Osaki (1995)](https://doi.org/10.1002/polb.1995.090330417) measured oriented PVDF films from 4 to 13 GHz, establishing direct microwave dielectric scale and anisotropy. [Osaki (1996)](https://doi.org/10.1295/polymj.28.323) followed the 4 GHz dielectric response from 30 to 102 C and showed pronounced temperature dependence. These are appropriate comparisons for the CF2 orientational correlation, not for M'' itself.",
        "",
        "[Kulek, Pawlaczyk, and Markiewicz (2002)](https://doi.org/10.1016/S0304-3886(02)00059-1) cover 1 MHz-1 GHz in poled and annealed PVDF-type foils. Absorption and electromechanical resonances depend strongly on processing, which prevents interpreting dielectric maxima as universal neat-PVDF segmental frequencies.",
        "",
        "[Tuncer, Wegener, and Gerhard-Multhaupt (2005)](https://doi.org/10.1016/j.jnoncrysol.2005.03.055) resolve distributions of relaxation times in alpha-phase PVDF and explicitly distinguish amorphous and crystalline contributions. [Sencadas et al. (2012)](https://doi.org/10.1140/epje/i2012-12041-x) combine mechanical and dielectric spectroscopy and show that stretching changes relaxation strength and spectral shape even when characteristic times are similar.",
        "",
        "[Mijovic, Sy, and Kwei (1997)](https://doi.org/10.1021/ma961774w) studied pure PVDF as well as PVDF/PMMA blends and found that the amorphous interphase and liquid-like amorphous regions in pure PVDF contribute one dielectrically indistinguishable non-Arrhenius relaxation mechanism. [Sy and Mijovic (2000)](https://doi.org/10.1021/ma9907035) extended the blend comparison over 11 frequency decades, including wholly amorphous, crystalline, and crystallizing samples, and separated all-amorphous, mixed, and crystalline alpha-type processes. These papers strongly support morphology-resolved nomenclature but the blend compositions are not numerical surrogates for neat amorphous PVDF.",
        "",
        "[Jiang et al. (2017)](https://doi.org/10.1016/j.cap.2016.10.011) measured hot-pressed PVDF from 20 Hz to 5 MHz and 20-200 C, applying Cole-Cole and Havriliak-Negami descriptions to distinguish amorphous-segment, crystalline, and charge-hopping/interphase processes. This expands the intermediate-frequency ladder and again shows why a single dielectric maximum cannot be assigned to the DMAx longitudinal loss without an observable and morphology qualification.",
        "",
        "[Kaszynska, Hilczer, and Biskupski (2012)](https://doi.org/10.1007/s00289-011-0660-3) combine 1-25 Hz mechanical, 100 Hz-1 MHz dielectric, and 90 MHz proton-NMR measurements. Their technique-specific characteristic times follow the same non-Arrhenius temperature dependence and a common VFT fit (tau0=1.23e-12 s, B=1388 K, TVFT=182 K). This directly supports using CF2 orientation as an independent segmental check while still keeping the observable definitions separate; their hot-pressed film is about 51% crystalline, so its fitted parameters are not imposed on the amorphous simulations.",
        "",
        "[Singh et al. (2006)](https://doi.org/10.1016/j.polymer.2006.06.023) map dielectric processes from 0.1 kHz to 10 MHz and 77-400 K in solution-grown and stretched films. [Ciocci Brazzano et al. (2013)](https://doi.org/10.1016/j.polymertesting.2013.07.004) compare free and clamped commercial piezoelectric PVDF from 10 Hz to 10 MHz and separate dielectric relaxation from electromechanical contributions. Together they reinforce that boundary condition and processing must be recorded alongside any relaxation frequency.",
        "",
        "[Mori et al. (2015)](https://doi.org/10.1016/j.molstruc.2014.12.004) extend the dielectric ladder to 0.2-6 THz for semicrystalline form-II PVDF. Crystalline phonons and a broad amorphous-fraction feature dominate that range, making it an upper-frequency context point rather than a direct DMAx mechanical comparison.",
        "",
        "## Relaxation nomenclature",
        "",
        "The amorphous segmental process is not named uniformly. Sencadas et al. call the principal amorphous mechanical process beta and reserve alpha_c for crystal-related motion; other dielectric maps use alpha_a/alpha_c/beta labels. The revision should therefore describe the simulated Fs and CF2 processes operationally and avoid assigning a literature Greek label solely from temperature or frequency.",
        "",
        "## Defensible conclusion for the manuscript",
        "",
        "The DMAx M* values occupy a plausible high-frequency longitudinal scale between morphology- and temperature-dependent acoustic benchmarks, but the literature does not supply a neat, fully amorphous PVDF sample measured under an equivalent fixed-lateral 25 GHz deformation. Dielectric measurements corroborate strong GHz segmental and dipolar dynamics but are not numerically interchangeable with mechanical loss. No directly equivalent neat, amorphous-PVDF measurement of the 25 GHz mechanical phase angle was identified. The literature therefore establishes observable-specific scale, processing sensitivity, and qualitative temperature trends rather than exact agreement.",
        "",
        "The complete evidence matrix, DOIs, frequency ranges, samples, and comparison limits are in `table_s2_native_frequency_literature.csv`.",
        "",
        "## Search audit and exclusions",
        "",
        "The primary-literature search was refreshed on 2026-08-25 using combinations of PVDF/poly(vinylidene fluoride), Brillouin scattering, longitudinal modulus, sound velocity, acoustic attenuation, dielectric relaxation, MHz, GHz, and 25 GHz. Citation chaining from the retained papers was also checked. The evidence matrix retains neat-PVDF studies whenever possible and records morphology, orientation, poling, annealing, confinement, temperature, and observable class.",
        "",
        "The search also identified a 2019 Kieffer–Heili conference abstract describing simultaneous tensile and BLS measurements of PVDF, but no peer-reviewed numerical dataset or full paper suitable for a quantitative table entry was available. Matsukawa et al. (doi:10.1016/j.ultras.2006.05.162) applied a hypersonic BLS geometry to a piezoelectric PVDF film, but the accessible report emphasizes temperature-dependent refractive index and birefringence rather than an equivalent complex longitudinal phase. Otani, Yoshihara, and Ohigashi (doi:10.1103/PhysRevE.64.051804) report BLS elastic response for single-crystalline P(VDF-TrFE), not neat PVDF. A further targeted search for picosecond-ultrasonic, hypersonic-attenuation, BLS-linewidth, and GHz complex-modulus measurements located methods papers, composites, copolymers, transducer applications, and electromagnetic studies, but no neat amorphous-PVDF complex longitudinal phase. These were excluded from the quantitative comparison rather than being used as surrogate validation. This refreshed search did not change the conclusion that no directly equivalent neat, fully amorphous PVDF 25 GHz fixed-lateral mechanical-phase measurement was identified.",
    ]
    (LITERATURE / "m4_literature_synthesis.md").write_text("\n".join(memo) + "\n")
    return result


def make_s5(anchor: pd.DataFrame, peaks: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.8))
    primary = anchor[
        anchor["model"].eq("Tg + 50 K reference")
        & anchor["relaxation_frequency_convention"].eq("f=1/tau")
    ]
    colors = {
        "PVDF_100chains_10monomers": "#2563eb",
        "PVDF_2chains_1600monomers": "#dc2626",
    }
    for structure, group in primary.groupby("structure"):
        axes[0].plot(group["input_anchor_C"], group["output_temperature_C"], marker="o", lw=2,
                     color=colors.get(structure), label=SYSTEM_LABEL.get(structure, structure))
    axes[0].set_xlabel("Input anchor (°C)")
    axes[0].set_ylabel("WLF-extrapolated output (°C)")
    axes[0].set_title("a) Anchor sensitivity (corrected Tg + 50 K convention)")
    axes[0].grid(alpha=0.25)
    axes[0].legend(frameon=False)

    markers = {"interior": "o", "upper_edge": "^", "lower_edge": "v", "failed_qc": "x"}
    for (structure, status), group in peaks.groupby(["structure", "peak_status"]):
        axes[1].scatter(group["temperature_C"], group["peak_frequency_ghz"],
                        marker=markers.get(status, "x"), s=45, alpha=0.8,
                        color=colors.get(structure), label=f"{SYSTEM_LABEL.get(structure, structure)}: {status}")
    axes[1].axhline(500.0, ls="--", lw=1, color="0.35", label="upper sampled edge")
    axes[1].set_xlabel("Temperature (°C)")
    axes[1].set_ylabel("Sampled maximum frequency (GHz)")
    axes[1].set_title("b) Loss-maximum censoring audit")
    axes[1].grid(alpha=0.25)
    axes[1].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    path = FIGURES / "figure_s5_anchor_and_peak_censor_diagnostics.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    return path


def make_s7(literature: pd.DataFrame) -> Path:
    plot_rows = [
        ("Guney", 2e6, "mechanical"), ("Kwan et al.", 1e7, "mechanical"),
        ("Bloomfield et al.", 0.5e6, "mechanical"), ("Bloomfield et al.", 12e6, "mechanical"),
        ("Ciocci Brazzano et al.", 10.0, "dielectric"), ("Ciocci Brazzano et al.", 10e6, "dielectric"),
        ("Kaszynska et al.", 1.0, "segmental mixed"), ("Kaszynska et al.", 90e6, "segmental mixed"),
        ("Jiang et al.", 20.0, "dielectric"), ("Jiang et al.", 5e6, "dielectric"),
        ("Kulek et al.", 1e6, "dielectric"), ("Kulek et al.", 1e9, "dielectric"),
        ("Osaki", 4e9, "dielectric"), ("Osaki", 13e9, "dielectric"),
        ("Sato et al.", 6e9, "mechanical"), ("Sato et al.", 40e9, "mechanical"),
        ("Zhou et al.", 10e9, "mechanical"),
        ("Mori et al.", 0.2e12, "dielectric"), ("Mori et al.", 6e12, "dielectric"),
        ("DMAx submitted grid", 10e9, "DMAx mechanical"), ("DMAx submitted grid", 500e9, "DMAx mechanical"),
    ]
    d = pd.DataFrame(plot_rows, columns=["study", "frequency_Hz", "observable_class"])
    studies = list(dict.fromkeys(d["study"]))
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    palette = {
        "mechanical": "#2563eb", "dielectric": "#f59e0b",
        "segmental mixed": "#7c3aed", "DMAx mechanical": "#dc2626",
    }
    for y, study in enumerate(studies):
        g = d[d["study"].eq(study)]
        xmin, xmax = g["frequency_Hz"].min(), g["frequency_Hz"].max()
        kind = str(g["observable_class"].iloc[0])
        ax.plot([xmin, xmax], [y, y], marker="o", lw=4, color=palette[kind], alpha=0.85)
    ax.set_xscale("log")
    ax.set_yticks(range(len(studies)), studies)
    ax.set_xlabel("Native measurement/simulation frequency (Hz)")
    ax.set_title("Native-frequency comparison ladder (observables kept separate)")
    ax.grid(axis="x", which="both", alpha=0.25)
    handles = [plt.Line2D([0], [0], color=color, lw=4, label=kind) for kind, color in palette.items()]
    ax.legend(handles=handles, frameon=False, loc="lower right")
    fig.tight_layout()
    path = FIGURES / "figure_s7_native_frequency_comparison.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    d.to_csv(TABLES / "native_frequency_figure_source.csv", index=False)
    return path


def make_s8(pdms_peaks: pd.DataFrame) -> Path:
    raw = pd.read_csv(PDMS_MASTER)
    raw = raw[
        raw["mode"].eq("tension_nvt_z_fixed_lateral")
        & raw["signal"].eq("szz_vir_MPa")
        & raw["parser"].eq("lockin")
    ].copy()
    prior = pd.read_csv(OLD / "final_revision_figure_s4_pdms_wlf_summary_used.csv")
    fig, axes = plt.subplots(2, 2, figsize=(12.8, 8.6))
    cmap = plt.get_cmap("viridis")
    norm = plt.Normalize(raw["temperature_K"].min(), raw["temperature_K"].max())
    selected = sorted(raw["temperature_K"].unique())[::4]
    for temperature in selected:
        group = raw[np.isclose(raw["temperature_K"], temperature)].sort_values("frequency_ghz")
        color = cmap(norm(temperature))
        axes[0, 0].plot(group["frequency_ghz"], group["storage_modulus_MPa"], marker="o", ms=3,
                        color=color, label=f"{temperature - 273.15:.0f} °C")
        axes[0, 1].plot(group["frequency_ghz"], group["loss_modulus_MPa"], marker="o", ms=3,
                        color=color, label=f"{temperature - 273.15:.0f} °C")
    for ax, ylabel, title in [
        (axes[0, 0], "M' (MPa)", "a) Constrained longitudinal storage response"),
        (axes[0, 1], "M'' (MPa)", "b) Constrained longitudinal loss response"),
    ]:
        ax.set_xscale("log")
        ax.set_xlabel("Frequency (GHz)")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.grid(alpha=0.25)
    axes[0, 0].legend(frameon=False, fontsize=7, ncol=2)
    axes[0, 1].axvline(500.0, ls="--", color="0.3", lw=1, label="upper edge")
    axes[0, 1].legend(frameon=False, fontsize=7, ncol=2)

    model_labels = ["Tg reference", "legacy Tg + 43 K"]
    outputs = prior["temperature_at_tau100_C"].to_numpy(float)
    axes[1, 0].scatter(outputs, [0, 1], s=75, color=["#2563eb", "#f59e0b"], zorder=3)
    axes[1, 0].axvline(-123.0, color="black", ls="--", label="experimental anchor")
    axes[1, 0].set_yticks([0, 1], model_labels)
    axes[1, 0].set_xlabel("WLF consistency-check temperature (°C)")
    axes[1, 0].set_title("c) Experiment-anchored WLF consistency checks")
    axes[1, 0].grid(axis="x", alpha=0.25)
    axes[1, 0].legend(frameon=False, fontsize=8)

    for status, group in pdms_peaks.groupby("peak_status"):
        axes[1, 1].scatter(group["temperature_C"], group["peak_frequency_ghz"],
                           marker="^" if status == "upper_edge" else "x", s=50, label=status)
    axes[1, 1].axhline(500.0, ls="--", color="0.3", lw=1)
    axes[1, 1].set_xlabel("Temperature (°C)")
    axes[1, 1].set_ylabel("QC-passing sampled maximum (GHz)")
    axes[1, 1].set_title("d) PDMS peak-censor/QC audit")
    axes[1, 1].grid(alpha=0.25)
    axes[1, 1].legend(frameon=False)
    fig.suptitle("PDMS existing-data validation: high-frequency response and anchored checks", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    path = FIGURES / "figure_s8_pdms_validation.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    return path


def write_manifest(outputs: list[Path], input_paths: list[Path]) -> None:
    rows = []
    for role, paths in (("input", input_paths), ("output", outputs)):
        for path in paths:
            if path.exists():
                rows.append(
                    {
                        "role": role,
                        "path": str(path.relative_to(ROOT)),
                        "size_bytes": path.stat().st_size,
                        "sha256": sha256(path),
                    }
                )
    pd.DataFrame(rows).to_csv(IMPL / "manifests/static_analysis_checksums.csv", index=False)


def main() -> None:
    ensure_dirs()
    pvdf_peaks, pdms_peaks = build_peak_tables()
    anchor = build_anchor_sensitivity()
    phase = build_phase_table()
    tensor = build_tensor_table()
    density_summary, density_boot = build_density_bootstrap()
    literature = build_literature_table()
    figures = [make_s5(anchor, pvdf_peaks), make_s7(literature), make_s8(pdms_peaks)]

    summary = {
        "pvdf_peak_counts": [
            {"structure": structure, "peak_status": status, "count": int(count)}
            for (structure, status), count in pvdf_peaks.groupby(["structure", "peak_status"]).size().items()
        ],
        "pvdf_included_peak_count": int(pvdf_peaks["included_in_fit"].sum()),
        "pdms_peak_counts": pdms_peaks.groupby("peak_status").size().to_dict(),
        "phase_degrees": dict(zip(phase["system"], phase["phase_deg"])),
        "small_density": density_summary.iloc[0].to_dict(),
        "tensor_rows": len(tensor),
        "density_bootstrap_rows": len(density_boot),
    }
    (IMPL / "analysis/static_analysis_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")

    outputs = list(TABLES.glob("*.csv")) + figures + [
        LITERATURE / "m4_literature_synthesis.md",
        IMPL / "analysis/static_analysis_summary.json",
    ]
    inputs = [PVDF_MASTER, PVDF_WLF, PVDF_25GHZ, DENSITY_SWEEP, DENSITY_STABILITY, PDMS_MASTER]
    write_manifest(outputs, inputs)
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
