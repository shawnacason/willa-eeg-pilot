# Willa EEG pilot: open analysis code

Two small pilot analyses for Willa, a not-for-profit life companion for neurodivergent people, being built to be as open source as possible. This pilot code is open source (MIT); the Willa app itself is not yet released. They test whether a simple analysis pipeline (signal complexity and band power) sees known brain-state differences in public EEG recordings, before it is used on anything new.

Both pilots use public data only. No recordings of the author or of any Willa user are in this repository.

## Results at a glance

| Pilot | Data | What was tested | Result |
|---|---|---|---|
| 1. Sleep | Sleep-EDF Expanded (PhysioNet), 20 healthy adults, one night each, channel Fpz-Cz | Does complexity separate sleep stages? | Deep sleep (N3) far lower than waking and dreaming sleep (0.307 vs 0.525 and 0.523) in 20 of 20 people. Waking and dreaming sleep did not differ (p = 0.43). |
| 1b. Emotiv headset | "EEG dataset of Fusion relaxation and concentration moods" (Albasri, Mendeley Data, DOI 10.17632/8c26dn6c7w.1, CC BY 4.0), 30 healthy adults, EMOTIV EPOC+, 14 channels | Positive control: does alpha at the back of the head rise with eyes closed? Then: is complexity lower with eyes closed? | Positive control held: alpha higher with eyes closed in 23 of 30 (p = 0.00009). Complexity prediction NOT supported (p = 0.07, direction opposite). About 4.9% of channel pieces were flat. |

The plan for pilot 1b was written before any of its recordings were opened. The null result is reported as a finding.

Full write-ups: `results/RESULTS_step1_sleep.md` and `results/RESULTS_step1b_emotiv.md`. Numbers: `results/*.json`. Figure: `results/step1_figure.png`.

## Run it

Python 3.11.

```
python3.11 -m venv env && . env/bin/activate
pip install -r requirements.txt
```

Pilot 1 (downloads Sleep-EDF through MNE on first run; the argument is the number of people):

```
python step1_sleep_complexity.py 20
```

Pilot 1b: download the dataset from Mendeley Data (DOI above) in a browser, unzip it into `data/emotiv_fusion/`, then:

```
python step1b_emotiv.py
DROP_FLAT=1 python step1b_emotiv.py   # same analysis with flat channel pieces removed
```

Each script writes its results JSON next to itself. The committed copies are in `results/`.

## Limits

- Healthy adults in both datasets, not the states Willa is meant to sense.
- Pilot 1 uses one frontal channel and sleep, not waking states.
- In pilot 1b the conditions ran in a fixed order, so time and condition are confounded.
- These pilots show that the pipeline works and is reported honestly. They are not evidence that any everyday state can be detected.

## Data credits

- Sleep-EDF Expanded: Kemp et al., PhysioNet. Goldberger et al. (2000), PhysioBank, PhysioToolkit and PhysioNet.
- Fusion relaxation and concentration moods: Ahmed Albasri, Mendeley Data, DOI 10.17632/8c26dn6c7w.1, CC BY 4.0.

## How this was made

The analyses were designed and run with help from Anthropic's Claude Code. Every number above is read from the results files in this repository.

## Frame

This is research for a wellness companion. It is not a medical device, not diagnosis and not therapy.

## Licence

Code: MIT (see `LICENSE`). Data belongs to its original authors under their licences.
