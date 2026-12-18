"""Build the eval: `build.py scan` finds candidate windows, `build.py final` draws the images in eval/labels.csv."""

import gzip
import io
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

API = "https://api.vitaldb.net/"
CACHE = Path("data/cache")
HR, PR, MBP = "Solar8000/HR", "Solar8000/PLETH_HR", "Solar8000/ART_MBP"
ECG, PPG, ART = "SNUADC/ECG_II", "SNUADC/PLETH", "SNUADC/ART"
PRESSORS = ["Orchestra/PHEN_RATE", "Orchestra/NEPI_RATE"]
LIMITS = {ECG: 6, PPG: 210, ART: 520}  # larger values are the missing-data code
GAP = 15  # beats/min
MIN_READINGS = 5  # 2-second readings, so 10 s


def fetch(path):
    """Read one API table, keeping a local copy."""
    file = CACHE / f"{path}.csv"
    if not file.exists():
        raw = urllib.request.urlopen(API + path, timeout=120).read()
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(raw)
    return pd.read_csv(io.BytesIO(file.read_bytes()), encoding="utf-8-sig", low_memory=False)


def track_ids():
    trks = fetch("trks")
    return trks.pivot_table(index="caseid", columns="tname", values="tid", aggfunc="first")


def numeric(tid, grid):
    """Put a 2-second numeric track on a regular time grid. Empty where nothing was reported."""
    df = fetch(tid).dropna()
    df.columns = ["t", "v"]
    s = df.groupby("t").v.mean()
    return s.reindex(grid, method="nearest", tolerance=2).to_numpy()


def waveform(tid, track):
    """Return (first sample time, sample interval, samples) with missing data as NaN."""
    file = CACHE / f"{tid}.npz"
    if not file.exists():
        raw = urllib.request.urlopen(API + tid, timeout=300).read()
        df = pd.read_csv(io.BytesIO(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw), low_memory=False)
        t = df.iloc[:2, 0].to_numpy(float)
        np.savez(file, t0=t[0], dt=t[1] - t[0], v=df.iloc[:, 1].to_numpy("float32"))
    z = np.load(file)
    return float(z["t0"]), float(z["dt"]), np.where(z["v"] < LIMITS[track], z["v"], np.nan)


def cut(wave, start, seconds):
    t0, dt, v = wave
    i = round((start - t0) / dt)
    v = v[max(i, 0) : i + round(seconds / dt)]
    return np.arange(len(v)) * dt, v


def scan(n_random=300):
    """List stretches during surgery where the ECG rate exceeds the pulse rate, or the pulse rate is missing."""
    cases = fetch("cases").set_index("caseid")
    tids = track_ids()
    ok = tids[[HR, PR, MBP, ECG, PPG, ART]].dropna().index
    ecg = cases.preop_ecg.reindex(ok).astype(str)
    arrhythmia = list(ok[ecg.str.contains("fibrillation|flutter|premature", case=False)])
    pressor = list(tids.loc[ok, PRESSORS].dropna(how="all").index)
    others = [c for c in ok if c not in set(arrhythmia + pressor)]
    chosen = arrhythmia + pressor + list(np.random.default_rng(0).choice(others, n_random, replace=False))

    def one(case):
        case = int(case)
        grid = np.arange(cases.opstart[case], cases.opend[case], 2.0)
        hr, pr, mbp = (numeric(tids.loc[case, t], grid) for t in (HR, PR, MBP))
        missing = np.isnan(pr) & ~np.isnan(hr)
        bad = pd.Series((hr - pr > GAP) | missing)
        rows = []
        for _, run in bad[bad].groupby((bad != bad.shift()).cumsum()[bad]):
            if len(run) >= MIN_READINGS:
                i = run.index
                m = mbp[i][(mbp[i] > 20) & (mbp[i] < 200)]
                rows.append(dict(case=case, start=grid[i[0]], seconds=2 * len(i), missing=missing[i].mean().round(2),
                                 hr=np.nanmedian(hr[i]), pr=np.nanmedian(pr[i]) if not missing[i].all() else np.nan,
                                 mbp=np.median(m) if len(m) else np.nan, pressor=case in set(pressor), preop_ecg=cases.preop_ecg[case]))
        return rows

    def safe(case):
        try:
            return one(case)
        except Exception as e:
            print("failed", case, repr(e)[:100])
            return []

    with ThreadPoolExecutor(12) as pool:
        rows = [r for rs in pool.map(safe, chosen) for r in rs]
    df = pd.DataFrame(rows)
    df.to_csv(CACHE / "candidates.csv", index=False)
    print(len(chosen), "cases scanned,", len(df), "windows in", df.case.nunique(), "cases")


def draw(row, tids, opstart, opend, review):
    """Draw one window. The review version adds the label, arterial line, pressure and 8 minutes of PPG."""
    tid, start = tids.loc[row.case], row.start
    grid = np.arange(start - 50, start + 70, 2.0)
    fig, axes = plt.subplots(5 if review else 3, 1, figsize=(14, 16 if review else 10.5))
    top, rest = axes[0], list(axes[1:])
    top.plot(grid - start, numeric(tid[HR], grid), ".-", color="#c0392b", label="Heart rate (ECG)")
    top.plot(grid - start, numeric(tid[PR], grid), ".-", color="#2a78d6", label="Pulse rate (PPG)")
    if review:
        top.plot(grid - start, numeric(tid[MBP], grid), ".-", color="0.6", label="Mean arterial pressure (mmHg)")
    top.axvspan(0, 20, color="0.5", alpha=0.2)
    top.set(title="Rates over 2 minutes (shaded: the 20 seconds below)", ylabel="beats/min", ylim=(0, 250), xlim=(-50, 70))
    top.legend(loc="upper right", ncols=3)

    ppg = waveform(tid[PPG], PPG)
    surgery = cut(ppg, opstart, opend - opstart)[1]
    ppg_range = np.nanpercentile(surgery[::50], [0.5, 99.5]) + [-2, 2]
    panels = [(ECG, "ECG, lead II", "mV")] + ([(ART, "Arterial line", "mmHg")] if review else []) + [(PPG, "PPG (pulse oximeter)", "no unit")]
    for (track, title, unit), ax in zip(panels, rest):
        t, v = cut(ppg if track == PPG else waveform(tid[track], track), start, 20)
        ax.plot(t, v, linewidth=0.8, color="black")
        ax.set(title=title, ylabel=unit, xlim=(0, 20))
        if track == PPG:
            ax.set_ylim(ppg_range)
    rest[len(panels) - 1].set_xlabel("seconds")
    if review:
        t, v = cut(ppg, start - 240, 480)
        rest[-1].plot(t[::5] - 240, v[::5], linewidth=0.4, color="black")
        rest[-1].axvspan(0, 20, color="0.5", alpha=0.3)
        rest[-1].set(title="PPG, 4 minutes before and after", xlabel="seconds", xlim=(-240, 240))
    for ax in axes:
        ax.grid(alpha=0.3)
    fig.suptitle(f"{row.id}: cause {row.cause}, case {row.case}\n{row.reason}" if review else row.id, fontsize=14)
    fig.tight_layout()
    fig.savefig(f"eval/{'review' if review else 'images'}/{row.id}.png", dpi=110)
    plt.close(fig)


def final():
    labels = pd.read_csv("eval/labels.csv")
    cases, tids = fetch("cases").set_index("caseid"), track_ids()
    assert cases.subjectid[labels.case].is_unique, "one window per patient"
    for row in labels.itertuples():
        for review in (False, True):
            draw(row, tids, cases.opstart[row.case], cases.opend[row.case], review)


if __name__ == "__main__":
    {"scan": scan, "final": final}[sys.argv[1]]()
