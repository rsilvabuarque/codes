"""Synthetic recovery tests for revision-specific analyses."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


static = load("static_revision", "build_static_revision_analysis.py")
relax = load("relaxation_revision", "analyze_equilibrium_relaxation.py")


def test_piecewise_breakpoint_recovery() -> None:
    temperature = np.linspace(140.0, 340.0, 40)
    breakpoint = 245.0
    low = 0.65 + 2.0e-4 * temperature
    high = (0.65 + 2.0e-4 * breakpoint) + 5.0e-4 * (temperature - breakpoint)
    specific_volume = np.where(temperature < breakpoint, low, high)
    data = pd.DataFrame({"temperature_K": temperature, "density_g_cm3": 1.0 / specific_volume})
    result = static.piecewise_details(data)
    assert result["breakpoint_interior"]
    assert result["low_branch_points"] >= 3
    assert result["high_branch_points"] >= 3
    assert abs(result["tg_K"] - breakpoint) < 1.0


def test_vft_and_leave_one_out_recovery() -> None:
    temperature = np.arange(280.0, 421.0, 20.0)
    log_tau_s = relax.vft_log10_tau(temperature, -12.0, 1000.0, 200.0)
    tau_ps = 10.0 ** log_tau_s * 1.0e12
    result = relax.fit_vft(temperature, tau_ps)
    assert abs(result["T0_K"] - 200.0) < 1.0e-4
    assert abs(result["Tg_tau_100s_K"] - 271.4285714) < 1.0e-4
    loo = relax.vft_leave_one_temperature_out(temperature, tau_ps)
    assert loo["fit_succeeded"].all()
    assert np.ptp(loo["Tg_tau_100s_K"]) < 1.0e-3


def test_edge_and_crossing_helpers() -> None:
    time = np.linspace(0.0, 10.0, 101)
    values = np.exp(-time / 2.0)
    assert abs(relax.crossing_time(time, values) - 2.0) < 0.01


def test_cf2_orientation_minimum_image() -> None:
    xyz = np.array([[9.8, 5.0, 5.0], [0.2, 5.3, 5.0], [9.4, 5.3, 5.0]])
    vector = relax.cf2_orientation_vectors(
        xyz, np.array([0]), np.array([1]), np.array([2]),
        np.array([10.0, 10.0, 10.0, 90.0, 90.0, 90.0]),
    )
    assert np.allclose(vector[0], [0.0, 1.0, 0.0], atol=1.0e-7)


def test_structure_factor_peak_prefers_principal_first_neighbor_peak() -> None:
    q = np.linspace(0.5, 3.5, 151)
    # A weak low-q pre-peak should not displace the dominant first-neighbor
    # maximum used for the self-intermediate scattering calculation.
    smooth = (
        1.0
        + 0.2 * np.exp(-0.5 * ((q - 0.90) / 0.05) ** 2)
        + 1.5 * np.exp(-0.5 * ((q - 1.18) / 0.07) ** 2)
    )
    selected = relax.select_structure_peak_index(q, smooth)
    assert abs(q[selected] - 1.18) < 1.0e-12


def test_public_system_identifiers_are_architecture_explicit() -> None:
    assert static.PUBLIC_STRUCTURE_ID == {
        "PVDF_10x100": "PVDF_100chains_10monomers",
        "PVDF_2x1600": "PVDF_2chains_1600monomers",
        "PVDF_larger_1600x2": "PVDF_2chains_1600monomers",
    }
    assert all("chains" in value and "monomers" in value for value in static.PUBLIC_STRUCTURE_ID.values())
