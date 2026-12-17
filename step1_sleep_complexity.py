"""Step 1: does EEG signal complexity track conscious level better than any one frequency band?

Data: Sleep-EDF Expanded (PhysioNet), healthy adults, one night each, expert-scored sleep stages.
Why sleep: REM is the sharp test. The body is unresponsive in both REM and deep sleep (N3),
but people woken from REM report dreams far more often. A real marker of consciousness
should put REM next to Wake and N3 far away. A marker of mere "arousal" will not.
"""
import json
import sys
from pathlib import Path

import numpy as np
import mne
from scipy import signal, stats

HERE = Path(__file__).parent
N_SUBJ = int(sys.argv[1]) if len(sys.argv) > 1 else 15
MAX_EPOCHS_PER_STAGE = 80
EPOCH_S = 30
RNG = np.random.default_rng(20261215)
STAGE = {"Sleep stage W": "W", "Sleep stage 1": "N1", "Sleep stage 2": "N2",
         "Sleep stage 3": "N3", "Sleep stage 4": "N3", "Sleep stage R": "REM"}
ORDER = ["W", "REM", "N1", "N2", "N3"]


def lz76(bits: str) -> int:
    """Lempel-Ziv 1976 complexity: count of new phrases in an exhaustive left-to-right parse."""
    i, c, n = 0, 0, len(bits)
    while i < n:
        k = 1
        # extend the phrase while it can still be copied from what came before
        while i + k <= n and bits[i:i + k] in bits[:i + k - 1]:
            k += 1
        c += 1
        i += k
    return c


def measures(x: np.ndarray, sf: float) -> dict:
    bits = "".join("1" if v else "0" for v in (x > np.median(x)))
    n = len(bits)
    lz = lz76(bits) * np.log2(n) / n  # normalised so white noise is about 1
    f, p = signal.welch(x, sf, nperseg=int(4 * sf))
    band = lambda lo, hi: p[(f >= lo) & (f < hi)].sum()
    total = band(0.5, 45)
    return {"lz": lz, "delta": band(0.5, 4) / total, "alpha": band(8, 13) / total,
            "gamma": band(30, 45) / total}


def one_subject(psg, hyp):
    raw = mne.io.read_raw_edf(psg, include=["EEG Fpz-Cz"], preload=True, verbose="error")
    raw.filter(0.5, 45, verbose="error")
    sf = raw.info["sfreq"]
    x = raw.get_data()[0] * 1e6
    ann = mne.read_annotations(hyp)
    labels = []  # (start_sample, stage) per 30 s epoch
    for onset, dur, desc in zip(ann.onset, ann.duration, ann.description):
        if desc not in STAGE:
            continue
        for k in range(int(dur // EPOCH_S)):
            labels.append((int((onset + k * EPOCH_S) * sf), STAGE[desc]))
    sleep_idx = [i for i, (_, s) in enumerate(labels) if s != "W"]
    # keep 30 min of wake either side of the night; daytime wake is full of movement artefact
    lo, hi = max(0, sleep_idx[0] - 60), min(len(labels), sleep_idx[-1] + 61)
    labels = labels[lo:hi]
    out = {}
    for st in ORDER:
        starts = [s for s, lab in labels if lab == st and s + int(EPOCH_S * sf) <= len(x)]
        if len(starts) > MAX_EPOCHS_PER_STAGE:
            starts = list(RNG.choice(starts, MAX_EPOCHS_PER_STAGE, replace=False))
        rows = []
        for s in starts:
            seg = x[s:s + int(EPOCH_S * sf)]
            if np.ptp(seg) > 500 or np.ptp(seg) < 1:  # drop gross artefact and flat line
                continue
            rows.append(measures(seg, sf))
        out[st] = rows
    return out


def auc(pos, neg):
    """Probability a random 'pos' epoch scores higher than a random 'neg' epoch."""
    u = stats.mannwhitneyu(pos, neg).statistic
    return u / (len(pos) * len(neg))


def main():
    files = mne.datasets.sleep_physionet.age.fetch_data(
        subjects=list(range(N_SUBJ)), recording=[1], path=str(HERE / "data"),
        on_missing="warn", verbose="error")
    subj = []
    for i, (psg, hyp) in enumerate(files):
        try:
            subj.append(one_subject(psg, hyp))
            print(f"subject {i}: " + " ".join(f"{s}={len(subj[-1][s])}" for s in ORDER), flush=True)
        except Exception as e:  # one bad file should not lose the night's run
            print(f"subject {i} FAILED: {e}", flush=True)

    keys = ["lz", "delta", "alpha", "gamma"]
    res = {"n_subjects": len(subj), "stage_means": {}, "paired": {}, "auc": {}}
    # per-subject stage means, then mean and SD across subjects
    means = {k: {st: np.array([np.mean([r[k] for r in s[st]]) if s[st] else np.nan for s in subj])
                 for st in ORDER} for k in keys}
    for k in keys:
        res["stage_means"][k] = {st: [float(np.nanmean(means[k][st])), float(np.nanstd(means[k][st]))]
                                 for st in ORDER}
        res["paired"][k] = {}
        for a, b in [("W", "N3"), ("REM", "N3"), ("W", "REM")]:
            ok = ~np.isnan(means[k][a]) & ~np.isnan(means[k][b])
            w = stats.wilcoxon(means[k][a][ok], means[k][b][ok])
            res["paired"][k][f"{a}_vs_{b}"] = {
                "n": int(ok.sum()), "p": float(w.pvalue),
                "subjects_where_first_is_higher": int((means[k][a][ok] > means[k][b][ok]).sum())}
        # per-subject AUC, epoch level: dreaming-or-awake vs deep sleep, and REM alone vs deep sleep
        a1, a2 = [], []
        for s in subj:
            n3 = [r[k] for r in s["N3"]]
            rem = [r[k] for r in s["REM"]]
            con = rem + [r[k] for r in s["W"]]
            if len(n3) >= 10 and len(con) >= 10:
                a1.append(auc(con, n3))
            if len(n3) >= 10 and len(rem) >= 10:
                a2.append(auc(rem, n3))
        res["auc"][k] = {"wake_or_rem_vs_n3": [float(np.mean(a1)), float(np.min(a1)), float(np.max(a1)), len(a1)],
                         "rem_vs_n3": [float(np.mean(a2)), float(np.min(a2)), float(np.max(a2)), len(a2)]}
    (HERE / "step1_results.json").write_text(json.dumps(res, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 4, figsize=(15, 4))
    titles = {"lz": "Complexity (Lempel-Ziv)", "delta": "Slow-wave share (0.5-4 Hz)",
              "alpha": "Alpha share (8-13 Hz)", "gamma": "Gamma share (30-45 Hz)"}
    for ax, k in zip(axes, keys):
        for j, st in enumerate(ORDER):
            v = means[k][st]
            ax.scatter(np.full(len(v), j) + RNG.uniform(-.12, .12, len(v)), v, s=14, alpha=.6, color="#555")
            ax.plot([j - .25, j + .25], [np.nanmean(v)] * 2, color="#c0392b", lw=2.5)
        ax.set_xticks(range(len(ORDER)), ORDER)
        ax.set_title(titles[k])
    fig.suptitle(f"Sleep-EDF, {len(subj)} adults, one dot per person (red bar = group mean)")
    fig.tight_layout()
    fig.savefig(HERE / "step1_figure.png", dpi=140)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
