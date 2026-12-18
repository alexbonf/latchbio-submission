# Cardiac and pulse oximeter data in VitalDB

This covers the ECG, blood pressure and pulse oximeter signals in VitalDB: what they are, how often they are available, how good they are, and how to clean them. For the rest of the dataset, see [data_overview.md](data_overview.md).

**In short**

- ECG and pulse oximeter signals are available in almost every case. Arterial line pressure is listed in a little over half.
- 3,458 cases list ECG, pulse oximeter and arterial waveforms together, all at 500 Hz.
- Heart rate, pulse rate and oxygen saturation are nearly complete during surgery. Arterial pressure needs the most cleaning.
- Waveforms loaded with `vitaldb` 1.7.2 can contain a missing-data code that looks like a huge real value. Mask it first (see [Cleaning](#cleaning)).

**Where the numbers come from**

- *Case counts* come from the full VitalDB track list (6,388 cases, checked December 2026). They count cases that list a track, whether or not the signal is usable.
- *Quality figures* come from a random sample of 100 cases, using readings between the recorded start and end of surgery. Treat them as estimates.
- *Waveform findings* come from cases 1, 3 and 4 only.

## Signals

### Waveforms (500 Hz)

| Signal | Track | Unit | Cases | What it shows |
|---|---|---|---|---|
| ECG, lead II | `SNUADC/ECG_II` | mV | 6,355 | Electrical activity of each beat; rhythm and beat timing |
| ECG, lead V5 | `SNUADC/ECG_V5` | mV | 3,390 | A second view, often used to look for ischemia |
| Pulse oximeter (PPG) | `SNUADC/PLETH` | none | 6,157 | Blood volume pulse at the sensor |
| Arterial pressure | `SNUADC/ART` | mmHg | 3,645 | Continuous pressure from an arterial line |
| Femoral arterial pressure | `SNUADC/FEM` | mmHg | 127 | The same, from the femoral artery |
| Central venous pressure | `SNUADC/CVP` | mmHg | 1,586 | Pressure near the right side of the heart |

The pulse oximeter waveform has no physical unit. Compare its shape and timing, not its absolute height, between patients.

### Numeric values

Most values arrive every 2 seconds. ST values arrive about every second.

| Signal | Track (`Solar8000/`) | Unit | Cases |
|---|---|---|---|
| Heart rate | `HR` | beats/min | 6,387 |
| Pulse rate from the oximeter | `PLETH_HR` | beats/min | 6,386 |
| Oxygen saturation | `PLETH_SPO2` | % | 6,386 |
| Arterial pressure: systolic, mean, diastolic | `ART_SBP`, `ART_MBP`, `ART_DBP` | mmHg | about 3,725 |
| Cuff pressure: systolic, mean, diastolic | `NIBP_SBP`, `NIBP_MBP`, `NIBP_DBP` | mmHg | about 5,750 |
| ST segment, lead II | `ST_II` | mm | 5,978 |
| ST segment, other limb leads | `ST_I`, `ST_III`, `ST_AVF`, `ST_AVL`, `ST_AVR` | mm | about 3,000 |
| Central venous pressure | `CVP` | mmHg | 1,608 |

Cardiac output and stroke volume come from separate monitors and exist for far fewer cases: 617 from EV1000 and 323 from Vigileo.

### Signals available together

| Combination | Cases |
|---|---|
| ECG II + pulse oximeter waveforms | 6,156 |
| ECG II + arterial waveforms | 3,644 |
| ECG II + pulse oximeter + arterial waveforms | 3,458 |
| ... plus central venous pressure waveform | 1,387 |
| ... plus ECG V5 (without central venous pressure) | 1,231 |
| Arterial and cuff mean pressure | 3,106 |

## Quality during surgery

"Coverage" is the share of surgery time with a reading, for the median case in the sample. Cuff values are repeated between measurements, so their coverage is not the number of measurements. The last column gives the 1st to 99th percentile, artifacts included.

| Signal | Cases in sample | Coverage | Median | 1st–99th percentile |
|---|---|---|---|---|
| Heart rate | 100 | 100% | 70 | 47–115 |
| Pulse rate | 100 | 99.9% | 70 | 47–113 |
| Oxygen saturation | 100 | 99.9% | 100 | 94–100 |
| Arterial systolic | 58 | 98.5% | 116 | 67–167 |
| Arterial mean | 58 | 100% | 82 | 49–130 |
| Arterial diastolic | 58 | 98.5% | 62 | 36–89 |
| Cuff mean | 91 | 96.3% | 84 | 53–125 |
| ST segment, lead II | 99 | 100% | 0.1 | -1.3–1.1 |
| Central venous pressure | 21 | 96.6% | 7 | -39–270 |

### Heart rate and pulse rate

Heart rate comes from the ECG, and pulse rate from the oximeter. They agreed within 5 beats/min in 94% of paired readings and differed by more than 10 in 3%. A large gap is a useful warning: either one sensor is wrong, or some heartbeats are not producing a pulse.

### Oxygen saturation

Saturation is usually at or near 100%, so there is little variation to model. Readings below 90% made up 0.3% of the total during surgery but 4.0% outside it, when sensors are often being attached or removed. Twenty of the 100 cases had at least one reading below 90% during surgery.

### Arterial pressure

- **Some lines are not usable.** Of 58 sampled cases listing arterial mean pressure, 6 failed a basic check (readings for over 80% of surgery, with over 90% of them between 30 and 180 mmHg). Three had no readings during surgery at all.
- **Spikes are common.** Of the 52 cases that passed, 45 had at least one mean pressure above 180 mmHg. Blood sampling and line flushing are likely causes.
- **Spikes leave a clue.** Of the 1,403 mean readings above 180 mmHg in those 52 cases, 90% had no matching systolic value. The monitor keeps reporting a mean when it cannot find a pulse.
- **Low pressure is present.** After removing values outside 30–180 mmHg, the median case spent 2.5 minutes with a mean pressure below 65 mmHg, and 12 of the 52 spent 10 minutes or more.

### Cuff pressure

In sampled cases without an arterial line, the value changed about every 2.5 minutes. The 2-second readings in between repeat the last measurement, so do not count them as separate measurements. Where an arterial line is used, cuff readings often stop early: in case 1 there are none during surgery.

### Central venous pressure

This is the least reliable numeric signal here: 9% of readings fell outside -5 to 40 mmHg. Check each case before using it.

## Example cases

Values are during surgery, before cleaning.

| | Case 1 | Case 3 | Case 4 |
|---|---|---|---|
| Patient | 77, male | 62, male | 74, male |
| Operation | Low anterior resection | Cholecystectomy | Distal gastrectomy |
| Surgery length | 145 min | 32 min | 255 min |
| Heart rate, median (range) | 72 (57–116) | 83 (64–98) | 74 (60–103) |
| Oxygen saturation, median (range) | 99 (96–100) | 99 (98–100) | 100 (98–100) |
| Mean pressure, median (range) | 80 (-70–346), arterial | 76 (66–81), cuff | 70 (34–265), arterial |
| Good for | Arterial artifacts | Cuff-only monitoring | Long recording, missing-data code |

To download and plot them, run:

```
uv run python src/latchbio_submission/explore.py
```

For each case this saves a cardiac plot, an oximeter plot and a 20-second waveform plot in `data/`.

## Cleaning

### 1. Mask the missing-data code in waveforms

Missing waveform samples are stored as the raw value 65535. `vitaldb` 1.7.2 converts this to a number instead of `NaN`, in both `VitalFile` and `load_case`. The track CSVs from the web API leave these samples blank.

| Waveform | Value that means "missing" | Highest value the recorder can store |
|---|---|---|
| `SNUADC/ECG_II` | 642.17 | 5.15 |
| `SNUADC/PLETH` | 25,686.95 | 205.8 |
| `SNUADC/ART` | 64,217.37 | 514.5 |

In case 4 this affects 19 seconds in the middle of surgery, around minute 287.6. In case 3 it affects 18 seconds, mostly around minute 20.7. Case 1 has none.

```python
import vitaldb

LIMITS = {"SNUADC/ECG_II": 6, "SNUADC/PLETH": 210, "SNUADC/ART": 520}

waves = vitaldb.VitalFile("data/4.vital").to_pandas(list(LIMITS), 1 / 500)
for track, limit in LIMITS.items():
    waves[track] = waves[track].where(waves[track] < limit)
```

### 2. Keep only the surgery period

Use `opstart` and `opend` from the clinical table. This removes most readings from sensors being attached or removed.

### 3. Remove implausible values

These limits are starting points chosen for this overview, not clinical standards.

| Signal | Keep |
|---|---|
| Heart rate, pulse rate | 30–200 beats/min |
| Oxygen saturation | 70–100% |
| Arterial systolic | 40–250 mmHg |
| Arterial mean | 30–180 mmHg, and only where systolic is present |
| Arterial diastolic | 15–150 mmHg |
| Central venous pressure | -5–40 mmHg |

Limits alone will not catch a false value inside the normal range. Check important events against the waveform.

### 4. Choose the sampling rate

- **Numeric values:** use a 2-second interval. A 1-second grid leaves about half the rows empty.
- **Waveform shape:** 100 Hz is enough for plots and general pulse shape.
- **Beat timing:** keep the full 500 Hz for heart rate variability or ECG intervals.

## What you can study

| Question | Signals | Main difficulty |
|---|---|---|
| Is a low or high pressure reading real? | Arterial waveform and numbers | Needs checking against the waveform |
| Can low blood pressure be predicted? | Arterial waveform, heart rate | Treatment changes the outcome and may not be recorded with a time |
| Can pressure be estimated without an arterial line? | ECG, pulse oximeter, arterial waveform | Needs testing on patients not used for training |
| How regular is the heartbeat? | ECG | Electrocautery noise |
| Which sensor is wrong when rates disagree? | Heart rate, pulse rate, both waveforms | Disagreements are rare |

**A caution on timing between signals.** The delay from heartbeat to pulse is often used to estimate blood pressure. Here, each waveform may carry its own processing delay from the monitor. In case 4 the oximeter pulse peaks close to the *next* ECG beat. Do not treat the raw delay as a physiological travel time without checking this.

**Recommended start:** detecting false arterial pressure readings. The artifacts are common, the waveform provides a way to check the answer, and cases 1 and 4 already contain examples.

## Limits

- All cases come from one hospital in Seoul and are non-cardiac surgery.
- Cases with an arterial line are a selected group: median surgery length is 150 minutes, against 69 for other cases, and 16% are ASA class 3 or higher, against 6%. Results may not apply to everyone.
- Some patients had more than one operation. Split training and test sets by `subjectid`, not `caseid`.

## Source

Lee, H.-C. et al. VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Scientific Data* 9, 279 (2022). https://doi.org/10.1038/s41597-022-01411-5. Data licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
