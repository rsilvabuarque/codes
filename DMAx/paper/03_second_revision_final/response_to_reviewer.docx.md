# Extracted text: response_to_reviewer.docx


Response to Reviewer — Second Revision

High-throughput computational dynamic mechanical analysis with DMAx

We thank the reviewer for identifying the experiment-anchor circularity. We agree with all major and minor comments. All required revision analyses and the scoped feasibility assessment are complete. The latter is documented transparently below but is not used to make a VFT-derived glass-transition claim.

M1: experiment-anchor dependence

Reviewer comment: With T_ref set to the experimental Tg and literature C1/C2, the extrapolated Tg is strongly constrained toward the anchor: near Tg the universal WLF slope is ~C1/C2 ≈ 0.34 decades/°C, so even an order-of-magnitude error in the simulated alpha-relaxation frequency shifts the result by only a few °C. Agreement within 2–12 °C is close to guaranteed by construction. Please address this by at least one of: (a) a sensitivity test displacing the anchor by ±20 °C and reporting how the output tracks it; (b) an independent C1/C2 or VFT fit from simulated tau_alpha(T) over an expanded window; (c) a fully computational anchor (e.g., the density-based Tg of Fig. S3) so the pipeline contains no experimental input; or (d) validation at native frequencies (see M4).

Response: We agree. We implemented the anchor-sensitivity, computational-density-anchor, and native-frequency alternatives. We additionally completed a scoped equilibrium-relaxation feasibility assessment, but its acceptance tests do not support a 100 s VFT extrapolation; it is therefore documented in this response rather than used as an additional Tg claim. The original experiment-anchored result is no longer presented as an independent prediction, and no predictive-superiority claim is retained.

M1(a): anchor sensitivity

Implementation item: Option (a): displace the anchor by −20, 0, and +20 °C and report input–output tracking.

Response: Completed. Under the corrected Tg+50 K convention, input-versus-output slopes are 0.937 (100×10 system) and 0.905 (2×1600 system); ±20 °C in the anchor produces approximately ±18–19 °C in the output. We now state that the prior agreement was largely imposed by construction and retain the curves only as sensitivity checks.

M1(b): independent simulated relaxation

Implementation item: Option (b): fit VFT behavior from simulated tau_alpha(T) over an expanded window.

Response: We completed a deliberately bounded feasibility assessment: three independent 450 K parents per system, branches from 280 to 420 K, and cumulative 2, 5, and nominal 10 ns NVT production. Backbone Fs(q,t) was evaluated at the three-parent structure-factor peak q=1.18 Å−1, with CF₂ orientational C1(t) as an independent check; the primary time was the direct Fs=1/e crossing. The prespecified gate required at least five resolved temperatures, at least two decades of accepted time span, monotonic slowing, a physical T0, and leave-one-temperature-out stability within 25 K. The exploratory equilibrium-relaxation campaign did not meet the prespecified requirements for a reliable 100 s VFT extrapolation (100×10: 7 resolved temperatures, 2.32 decades, leave-one-temperature-out range 46.4 K; 2×1,600: 5 resolved temperatures, 1.39 decades, leave-one-temperature-out range 32.9 K); no VFT-derived Tg is reported. The lowest-temperature large-system trajectories require 32–44 ns merely to satisfy the conservative Trun≥5τα resolution gate, so a nominal 20 ns extension would still fail. We therefore do not continue this resource-intensive route and do not report its diagnostic parameter values or a VFT-derived Tg in the manuscript or SI. The campaign record is included below solely to make this decision auditable.

M1(c): computational density anchor

Implementation item: Option (c): use the density-based Tg as a fully computational reference anchor.

Response: Completed. The existing 100×10 sweep gives Tg=264.42 K (95% CI 259.29–266.44 K). The protocol-matched 2×1,600 density sweep gives only a formal two-line intersection at 354.55 K (81.40 °C), above the 338.15 K sampled limit, with a 95% moving-block-bootstrap interval of 248.57–358.34 K. The large-system result was rejected by the preregistered density-anchor criteria. The density-anchored WLF calculation remains a sensitivity only because its DMA maximum is edge-censored.

M1(d): native-frequency validation

Implementation item: Option (d): validate at native frequencies.

Response: Completed as a literature-only analysis. We compare M* directly with longitudinal BLS/ultrasonic quantities and compare CF2 orientational relaxation with dielectric spectra only as a distinct segmental observable. No equivalent neat amorphous-PVDF 25 GHz mechanical phase measurement was found, so the literature establishes scale and trends rather than exact agreement.

M2: predictive-superiority claims

Reviewer comment: The statements that DMAx "reduces the absolute Tg prediction error by 21.5 °C" and is "77–91% closer to experiment than traditional computational density-based methods" must be removed or substantially qualified: an experiment-anchored extrapolation cannot be fairly benchmarked against a blind prediction. These claims may be reinstated if M1(b) or M1(c) is implemented. The Abstract should match the more careful framing already partially present in the Discussion.

Response: Completed. The Abstract, Results, Discussion, Conclusions, and captions no longer claim superior Tg accuracy. We did not reinstate the claims. The 15% cost statement was moved to the SI and qualified as workload/hardware specific.

M3: edge-censored maxima

Reviewer comment: The Methods note the apparent loss maximum "often occurs near the upper edge of the simulated frequency window." If edge-censored rather than resolved, the one data-derived ingredient of the extrapolation is unreliable. Please state, per system and temperature, whether the maximum lies strictly inside the 10–500 GHz window, and flag or exclude edge-censored points.

Response: Completed. Table S1 contains interior/lower_edge/upper_edge/failed_qc/included_in_fit/exclusion_reason fields. The audit finds 39/40 maxima at 500 GHz and one interior point. All edge and failed-QC maxima are excluded; no temperature-dependent peak fit is attempted.

M4: GHz/MHz literature

Reviewer comment: Rather than extrapolating ten-plus decades down to conventional DMA — the step that forced the anchoring in M1 — the authors should compare simulated GHz observables against experiments operating at or near those frequencies: Brillouin light scattering (~1–30 GHz longitudinal modulus, with a Poisson-ratio conversion or a longitudinal simulation mode), broadband dielectric spectroscopy (alpha-relaxation frequency–temperature maps to MHz–GHz, comparable to the simulated f_alpha(T) without any WLF anchoring), and picosecond-ultrasonic or MHz ultrasonic/QCM data as intermediate rungs. A literature-only comparison using published PVDF data would suffice, noting sample morphology (typically semicrystalline).

Response: Completed in a new native-frequency discussion, Figure S7, and Table S2, which retains 19 primary studies after an expanded search and records each frequency range, observable, morphology, and comparison limit. Mechanical longitudinal modulus, dielectric loss, mixed segmental relaxation, and acoustic attenuation are not treated as interchangeable. The closest numerical BLS benchmarks imply M≈11.7 GPa for semicrystalline alpha-PVDF at 20 °C and ≈2.2 GPa for molten PVDF at 180 °C, with morphology/temperature caveats. A targeted search found no neat, fully amorphous PVDF measurement of the equivalent 25 GHz complex longitudinal phase, so no exact-agreement claim is made.

M5: PDMS

Reviewer comment: PDMS validation (suggestion, not a requirement). The PDMS master-curve results shown in the response letter (−129.1 / −135.4 °C vs. −123 °C experimental) directly support the paper's claims; I encourage including them in this paper's SI rather than deferring to a follow-up.

Response: Completed without new simulations. Figure S8 restores the existing PDMS response and labels −129.1/−135.4 °C as experiment-anchored consistency checks, not blind validation; its peak censoring and QC are reported.

m1: 25 GHz phase

Reviewer comment: The discussion of the simulated phase lag at 25 GHz versus experimental expectations (previous Minor Comment 7) still does not appear in the manuscript; a brief quantitative statement would suffice.

Response: Completed. At 297.124 K, δ=arctan(M″/M′) is 18.58±0.37° and 20.04±0.63° for the small and large PVDF systems, respectively (SEM, n=5).

m2: numbering and typographical audit

Reviewer comment: Verify SI figure numbering (the response letter credits "Fig. S3" for the corrected modulus behavior, but S3 in the manuscript is the density-based Tg analysis) and correct typographical errors, e.g., "workflwow," "After identify the optimal strain size," "Tgwindow."

Response: Completed. The revision also resolves 100×10 versus 10×100 labels, actual equilibration durations, unsupported entanglement language, duplicate Meng reference, density morphology wording, Tg+43 versus Tg+50, finite-amplitude versus linear claims, and every fixed-lateral use of Young’s modulus.

Simulation scope and final decision: the missing large-system part of M1(c) and the bounded M1(b) feasibility assessment were the only new simulations. No additional DMA frequency grid, M4 simulation, PDMS simulation, phase calculation, or minor-comment simulation is needed. Because M1(a), M1(c), M1(d), M3, and M4 independently address the review, no additional VFT production is required for this revision.

M1(b) feasibility record (response-only; no manuscript VFT claim)

Machine-readable source: m1b_10ns_vft_decision.csv


## Table 1


system | resolved_temperatures | relaxation_span_decades | loo_Tg_range_K | vft_accepted | decision

100 chains × 10 monomers | 7 | 2.321 | 46.36 | False | not used for a Tg claim

2 chains × 1600 monomers | 5 | 1.387 | 32.86 | False | not used for a Tg claim
