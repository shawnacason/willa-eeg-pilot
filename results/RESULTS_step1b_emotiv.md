# Step 1b: the pilot pipeline on an Emotiv headset recording

## Plan, written 2026-12-16 BEFORE any recording was opened

**Why:** The pilot so far (step 1) ran only on sleep-lab recordings. This checks whether the same measures work on data from Emotiv's own hardware.

**Data:** "EEG dataset of Fusion relaxation and concentration moods", Ahmed Albasri, Mendeley Data, DOI 10.17632/8c26dn6c7w.1, licence CC BY 4.0. Read from the dataset's own description on 2026-12-16: 30 healthy adults aged 18 to 40, EMOTIV EPOC+, 14 channels, 250 samples per second, 4 sessions per person, each session 3 minutes: minute 1 eyes open and relaxed, minute 2 a concentration task on screen, minute 3 eyes closed and relaxed. 120 EDF files, 155 MB. The authors say some recordings contain artifacts left in on purpose.

**Measures (same definitions as step 1):** Lempel-Ziv complexity (signal split at its median, LZ76, normalised) and band shares of 0.5 to 45 Hz power (alpha 8 to 13 Hz, gamma 30 to 45 Hz).

**Processing, fixed in advance:** band-pass 0.5 to 45 Hz. Each minute cut into 10-second pieces, dropping the first and last 5 seconds of each minute to stay clear of the transitions. Measures computed per channel per piece, then averaged within person and condition. Alpha is read at the two back sensors (O1, O2); complexity is averaged across all 14 sensors. No artifact rejection beyond the filter. One value per person per condition; paired Wilcoxon tests across people.

**Predictions:**
1. POSITIVE CONTROL. Alpha share at O1 and O2 is higher with eyes closed than with eyes open. This is the oldest finding in EEG. If the pipeline cannot see it on this headset, nothing else here is trusted.
2. Complexity is lower with eyes closed than with eyes open.
3. Concentration versus eyes-open relaxation: no prediction for complexity. Reported whatever it shows.

**Limits known in advance:** healthy adults, not the states the study is about; one-minute conditions in a fixed order, so time and condition are confounded; minute boundaries are taken from the description, not from event markers, unless the files carry markers; EPOC+ and not the EPOC X requested in the grant; gamma at the scalp is partly muscle.

Results are added below once computed. Nulls are reported.

---

## Results, run 2026-12-16

Script: `step1b_emotiv.py`. Numbers: `step1b_results.json` (planned run) and `step1b_results_dropflat.json` (extra check). All 30 people, 120 files, one value per person per condition, paired Wilcoxon tests.

**What differed from the dataset's description:** the files are sampled at 256 per second, not the 250 the description states. All 120 files are 180 seconds long with 14 channels and carry no event markers, so the minute boundaries come from the description.

### Planned run

| Measure | Eyes open | Task | Eyes closed | Closed vs open | Task vs open |
|---|---|---|---|---|---|
| Alpha share at O1, O2 | 0.107 | 0.106 | 0.185 | higher closed in 23 of 30, p = 0.00009 | no difference, p = 0.25 |
| Complexity, 14 channels | 0.418 | 0.429 | 0.429 | higher closed in 19 of 30, p = 0.07 | higher in task in 16 of 30, p = 0.09 |
| Gamma share | not computable | not computable | not computable | | |

| Prediction | Verdict |
|---|---|
| 1. Positive control: alpha rises with eyes closed | **HELD.** 23 of 30 people, p = 0.00009. The pipeline sees the oldest effect in EEG on Emotiv hardware. |
| 2. Complexity is lower with eyes closed | **NOT SUPPORTED.** No reliable difference, and the direction leaned the other way (p = 0.07). |
| 3. Concentration vs eyes-open rest, complexity | No reliable difference (p = 0.09). |

### A data problem found during the run, and one extra check NOT in the plan

1,244 of 25,200 channel-pieces (4.9%) were a perfectly flat line: no signal at all on that sensor for those 10 seconds. A flat line has no power, which made the gamma share uncomputable, and it reads as very low complexity, which pulls the 14-channel average down. The plan said no artifact rejection, so the planned run above is reported as it came out.

Extra check, post hoc, with flat channel-pieces skipped:

| Measure | Eyes open | Task | Eyes closed | Closed vs open | Task vs open |
|---|---|---|---|---|---|
| Alpha share at O1, O2 | 0.107 | 0.106 | 0.185 | 23 of 30, p = 0.00009 (unchanged) | p = 0.25 |
| Complexity, 14 channels | 0.426 | 0.437 | 0.436 | 19 of 30, p = 0.10 | 17 of 30, p = 0.10 |
| Gamma share | 0.068 | 0.072 | 0.067 | no difference, p = 0.90 | no difference, p = 0.35 |

The conclusions do not change.

### What this does and does not show

- It shows the pipeline reads raw data from an Emotiv EPOC+ and recovers a known effect in most people.
- It shows that real consumer-headset recordings have dropouts (about 1 in 20 sensor-pieces here), so the study needs a signal-quality step. That is a finding for the methods.
- It does NOT show that complexity separates waking states. In sleep it separated deep sleep in 20 of 20 people. Between eyes open, a task and eyes closed, in healthy adults, on one-minute blocks, it did not. That is a null, reported as one.
- Limits stand as written in the plan: healthy adults, fixed order (time and condition confounded), one minute per condition, no markers, EPOC+ not EPOC X.

Credit: Albasri, A. (2019), "EEG dataset of Fusion relaxation and concentration moods", Mendeley Data, V1, doi: 10.17632/8c26dn6c7w.1, CC BY 4.0.
