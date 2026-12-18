from pathlib import Path

import matplotlib.pyplot as plt
import vitaldb

CASES = [1, 3, 4]

# track name: (subplot title, unit)
CARDIAC = {
    "Solar8000/HR": ("Heart rate, from the ECG", "beats/min"),
    "Solar8000/ART_SBP": ("Systolic blood pressure: peak of each heartbeat (arterial line)", "mmHg"),
    "Solar8000/ART_MBP": ("Mean blood pressure: average over each heartbeat (arterial line)", "mmHg"),
    "Solar8000/ART_DBP": ("Diastolic blood pressure: lowest point between heartbeats (arterial line)", "mmHg"),
    "Solar8000/NIBP_MBP": ("Mean blood pressure, from an inflatable arm or leg cuff", "mmHg"),
    "Solar8000/ST_II": ("ECG ST level: shifts can be a sign of heart strain (lead II)", "mm"),
}
OXIMETER = {
    "Solar8000/PLETH_SPO2": ("Blood oxygen saturation", "%"),
    "Solar8000/PLETH_HR": ("Pulse rate, from the pulse oximeter", "beats/min"),
}
WAVEFORMS = {
    "SNUADC/ECG_II": ("ECG: electrical activity of the heart (lead II)", "mV"),
    "SNUADC/ART": ("Blood pressure inside an artery (arterial line)", "mmHg"),
    "SNUADC/PLETH": ("Pulse oximeter: blood volume pulse under the sensor", "no unit"),
}

CARDIAC_CAPTION = """How to read this plot: each dot is one reading, and time runs from left to right. All panels share the same time axis, so a change
that appears in several panels at once is more likely to be real. Brief, extreme jumps in blood pressure, or values near or below zero, are
usually measurement errors, for example when blood is drawn from the line. Flat steps in the cuff panel are one measurement repeated
until the next. The vertical scale differs between panels. An empty panel means the signal was not recorded for this patient."""

OXIMETER_CAPTION = """How to read this plot: each dot is one reading, and time runs from left to right. Oxygen saturation is usually close to 100% during
surgery. A sudden drop at the very start or end often means the sensor was being attached or removed, not that the patient was short of
oxygen. Pulse rate should closely follow the heart rate in the cardiac plot; if they differ, one of the sensors may be wrong.
The vertical scale does not start at zero, so small changes can look large."""

WAVEFORMS_CAPTION = """How to read this plot: this is a 20-second close-up of the raw signals. In the ECG, each tall spike is one heartbeat. In the two panels
below it, each wave is the pulse of blood produced by a heartbeat, so all three should repeat at the same pace. In the blood pressure
panel, the top of each wave is the systolic pressure and the bottom is the diastolic. Compare the shape and rhythm of the waves, not the
exact delay between panels, which the monitor can alter. An empty panel means the signal was not recorded for this patient."""

WAVEFORM_START = 30  # minutes
WAVEFORM_SECONDS = 20


def plot(df, tracks, title, xlabel, caption, style, filename):
    axes = df.plot(subplots=True, figsize=(12, 2 * len(tracks)), style=style, markersize=2, linewidth=1, color="#2a78d6", legend=False)
    for ax, (name, unit) in zip(axes, tracks.values()):
        ax.set_title(name, loc="left", fontsize=11)
        ax.set_ylabel(unit)
        ax.grid(alpha=0.3)
    plt.xlabel(xlabel)
    plt.suptitle(title, fontsize=14)
    plt.tight_layout()
    plt.figtext(0.05, -0.02, caption, va="top", fontsize=10, linespacing=1.5)
    plt.savefig(f"data/{filename}.png", bbox_inches="tight")
    plt.close()


Path("data").mkdir(exist_ok=True)

for case in CASES:
    vf = vitaldb.VitalFile(case)
    vf.to_vital(f"data/{case}.vital")

    minutes = "Minutes from start of recording"
    df = vf.to_pandas(list(CARDIAC), 2)  # one row every 2 seconds
    df.index = df.index * 2 / 60
    plot(df, CARDIAC, f"Case {case}: heart and blood pressure, before, during and after surgery", minutes, CARDIAC_CAPTION, ".", f"{case}_cardiac")

    df = vf.to_pandas(list(OXIMETER), 2)
    df.index = df.index * 2 / 60
    plot(df, OXIMETER, f"Case {case}: pulse oximeter, before, during and after surgery", minutes, OXIMETER_CAPTION, ".", f"{case}_oximeter")

    df = vf.to_pandas(list(WAVEFORMS), 1 / 100)  # 100 rows per second
    start = WAVEFORM_START * 60 * 100
    df = df.iloc[start : start + WAVEFORM_SECONDS * 100].reset_index(drop=True)
    df.index = df.index / 100
    plot(df, WAVEFORMS, f"Case {case}: heartbeat by heartbeat", f"Seconds from minute {WAVEFORM_START}", WAVEFORMS_CAPTION, "-", f"{case}_waveforms")
