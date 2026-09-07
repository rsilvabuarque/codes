import pandas as pd
import pytest

from dmax2.analysis.master_curve import assess_frequency_sweep_peaks, require_interior_peaks


def test_peak_assessment_classifies_interior_and_edges():
    summary = pd.DataFrame(
        {
            "temperature_K": [300] * 3 + [320] * 3 + [340] * 3,
            "frequency_ghz": [10, 25, 50] * 3,
            "loss_modulus_MPa": [1, 3, 2, 3, 2, 1, 1, 2, 3],
            "status": ["ok"] * 9,
        }
    )
    result = assess_frequency_sweep_peaks(summary)

    assert result["peak_status"].tolist() == ["interior", "lower_edge", "upper_edge"]
    assert result["included_in_fit"].tolist() == [True, False, False]


def test_failed_qc_is_traceable_and_excluded():
    summary = pd.DataFrame(
        {
            "temperature_K": [300, 300, 300],
            "frequency_ghz": [10, 25, 50],
            "loss_modulus_MPa": [1, 3, 2],
            "status": ["ok", "bad_fit", "ok"],
        }
    )
    result = assess_frequency_sweep_peaks(summary)

    assert bool(result.loc[0, "failed_qc"])
    assert not bool(result.loc[0, "included_in_fit"])
    assert "failed_qc" in result.loc[0, "exclusion_reason"]


def test_peak_fit_fails_clearly_when_interior_series_is_too_small():
    peaks = pd.DataFrame({"included_in_fit": [True, False, False]})
    with pytest.raises(ValueError, match="at least 3 interior"):
        require_interior_peaks(peaks, minimum_interior_peaks=3)
