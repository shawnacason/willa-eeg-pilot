"""Step 1b: the step-1 measures on an Emotiv EPOC+ recording.

Plan fixed in RESULTS_step1b_emotiv.md before any file was opened. Data: Albasri, Mendeley Data,
DOI 10.17632/8c26dn6c7w.1 (CC BY 4.0). Each 3-minute file: minute 1 eyes open relaxed, minute 2
concentration, minute 3 eyes closed relaxed (from the dataset description; the files carry no markers).
"""
import glob
import json
import os
import re
from collections import defaultdict
from pathlib import Path

import mne
import numpy as np
from scipy import signal, stats

from step1_sleep_complexity import lz76

HERE = Path(__file__).parent
CONDS = {"open": 0, "task": 60, "closed": 120}   # start second of each minute
EDGE, PIECE = 5, 10                              # drop 5 s each side; 10 s pieces
BACK = ["O1", "O2"]
# Post-hoc sensitivity run, NOT in the plan: skip channel-pieces with no signal at all (flat line).
DROP_FLAT = os.environ.get("DROP_FLAT") == "1"


def measures(x, sf):
    # same definitions as step 1: median split, LZ76 normalised, band shares of 0.5-45 Hz power
    bits = "".join("1" if v else "0" for v in (x > np.median(x)))
    n = len(bits)
    f, p = signal.welch(x, sf, nperseg=int(4 * sf))
    band = lambda lo, hi: p[(f >= lo) & (f < hi)].sum()
    total = band(0.5, 45)
    return lz76(bits) * np.log2(n) / n, band(8, 13) / total, band(30, 45) / total


def main():
    per = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))  # subj -> cond -> measure -> values
    n_flat = n_all = 0
    files = sorted(glob.glob(str(HERE / "data/emotiv_fusion/**/*.edf"), recursive=True))
    for path in files:
        subj = re.search(r"(S\d{3})E\d{2}", path).group(1)
        raw = mne.io.read_raw_edf(path, preload=True, verbose="error")
        raw.filter(0.5, 45, verbose="error")
        sf = raw.info["sfreq"]
        data = raw.get_data()
        names = raw.ch_names
        for cond, t0 in CONDS.items():
            for k in range((60 - 2 * EDGE) // PIECE):
                a = int((t0 + EDGE + k * PIECE) * sf)
                seg = data[:, a:a + int(PIECE * sf)]
                flat = seg.std(axis=1) < 1e-12
                n_flat += int(flat.sum()); n_all += len(names)
                with np.errstate(invalid="ignore", divide="ignore"):
                    m = np.array([measures(seg[i], sf) for i in range(len(names))])
                if DROP_FLAT:
                    m[flat] = np.nan
                    if flat.all():
                        continue
                back = [names.index(c) for c in BACK]
                mean = np.nanmean if DROP_FLAT else np.mean
                per[subj][cond]["lz_all"].append(mean(m[:, 0]))
                per[subj][cond]["alpha_back"].append(mean(m[back, 1]))
                per[subj][cond]["gamma_all"].append(mean(m[:, 2]))
    subs = sorted(per)
    agg = np.nanmean if DROP_FLAT else np.mean
    table = {m: {c: [float(agg(per[s][c][m])) for s in subs] for c in CONDS}
             for m in ["lz_all", "alpha_back", "gamma_all"]}
    out = {"n_subjects": len(subs), "n_files": len(files), "sfreq": sf, "subjects": subs,
           "drop_flat": DROP_FLAT, "flat_channel_pieces": n_flat, "all_channel_pieces": n_all,
           "per_subject": table, "group": {}, "tests": {}}
    for m, t in table.items():
        out["group"][m] = {c: {"mean": float(np.mean(v)), "median": float(np.median(v))} for c, v in t.items()}
        for a, b in [("closed", "open"), ("task", "open"), ("closed", "task")]:
            x, y = np.array(t[a]), np.array(t[b])
            w = stats.wilcoxon(x, y)
            out["tests"][f"{m}:{a}_vs_{b}"] = {"p": float(w.pvalue), "n_higher_in_first": int((x > y).sum()),
                                               "n": len(x), "median_diff": float(np.median(x - y))}
    (HERE / ("step1b_results_dropflat.json" if DROP_FLAT else "step1b_results.json")).write_text(json.dumps(out, indent=1))
    print("flat channel-pieces", n_flat, "of", n_all)
    for k, v in out["group"].items():
        print(k, {c: round(d["mean"], 4) for c, d in v.items()})
    for k, v in out["tests"].items():
        print(k, f"p={v['p']:.2g}", f"{v['n_higher_in_first']}/{v['n']} higher in first", f"median diff {v['median_diff']:.4f}")


if __name__ == "__main__":
    main()
