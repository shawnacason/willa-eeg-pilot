# Step 1 result, run 2026-12-15

Data: Sleep-EDF Expanded (PhysioNet), 20 healthy adults, one night each, channel Fpz-Cz, up to 80 thirty-second epochs per stage per person. Script: `step1_sleep_complexity.py`. Numbers: `step1_results.json`. Figure: `step1_figure.png`.

| Measure | Wake | REM | N1 | N2 | N3 | Wake vs REM | REM vs N3 (AUC) |
|---|---|---|---|---|---|---|---|
| Complexity (Lempel-Ziv) | 0.525 | 0.523 | 0.561 | 0.471 | 0.307 | no difference, p = 0.43 | 0.99 |
| Gamma share 30-45 Hz | 0.038 | 0.016 | 0.027 | 0.008 | 0.002 | differs, p = 0.0003, higher awake in 18 of 20 | 0.98 |
| Slow-wave share 0.5-4 Hz | 0.785 | 0.734 | 0.706 | 0.794 | 0.926 | differs, p = 0.002 | 0.98 (inverted) |
| Alpha share 8-13 Hz | 0.045 | 0.051 | 0.067 | 0.044 | 0.015 | no difference, p = 0.09 | 0.93 |

Complexity was higher in Wake than N3 and in REM than N3 in 20 of 20 people.

Limits: one frontal channel, spontaneous EEG only (no magnetic pulse), sleep not anesthesia, stage is a proxy for experience (some dreaming happens in N2 and N3), gamma at the scalp is partly muscle. Step 2 (anesthetic potency vs computed quantum properties) not run.
