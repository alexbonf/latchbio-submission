# LLM Evaluation: Telling Real Heart-Rate Changes from Sensor Noise in VitalDB

Based on: Lee et al., *VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients*, Scientific Data 9:279 (2022). https://doi.org/10.1038/s41597-022-01411-5

## Research question

> **Can an LLM tell real heart-rate changes from sensor noise in surgical recordings, and when the ECG and pulse oximeter disagree, can it tell which sensor is wrong?**

## The gap

VitalDB deliberately keeps real-world noise in its recordings. The paper names the main types: sensors coming loose, arterial pressure jumping during blood draws, and electrocautery interference in the ECG and brain signals. It also states:

> "These noises have not been removed as they are essential elements for developing practical algorithms including data preprocessing."

**But it never marks where the noise occurs.** Across 6,388 operations there are no noise labels, so nobody can measure how well a cleaning method works, and every model built on VitalDB inherits errors nobody has measured.

## How the LLM solves it

### Input
A window of 30–60 seconds from one operation, shown as a chart with:
- the raw ECG waveform (500 Hz)
- the raw pulse oximeter (PPG) waveform (500 Hz)
- the two heart-rate readings the monitor reported over that window (every 2 s)

### Task
Sort each window into one of four classes and give a short reason:

| Class | Meaning |
|---|---|
| 1. Normal | Both sensors agree and the signal is stable |
| 2. Real event | Both sensors agree on a genuine change, such as heart rate rising |
| 3. ECG noise | The ECG is wrong and the PPG is right |
| 4. PPG noise | The PPG is wrong and the ECG is right |

Example reason: *"Flat PPG trace, sensor probably detached."*

### Answer key
1. **Automatic first pass.** If the two heart rates are more than about 10 beats per minute apart, label the window as noise. Simple checks on each signal then decide which sensor failed: a flat line, an impossible value, or a burst of high-frequency noise.
2. **Checked subset.** You or an expert review a few hundred windows against a written guide. This estimates how often the automatic labels are wrong, and these reviewed windows become the test set you report results on.

### What to measure
- Accuracy and F1 score for each class
- **Which-sensor accuracy:** when noise is present, did it blame the right device?
- **False alarms on real events:** how often it calls a real change "noise". This is the clinically dangerous mistake.

### What to compare against
- The rule-based labeller itself
- Standard signal-quality measures for ECG and PPG
- The LLM with different inputs: a chart image, a table of numbers, or a written summary of the trends

### Optional second track
Test whether an LLM agent can write the cleaning pipeline itself with the `vitaldb` Python package: lining up tracks, handling gaps and applying the rules. Score its output against your own labels.

## Why heart rate

Four quantities in VitalDB are measured by more than one device: heart rate, blood pressure, oxygen saturation and breathing rate. Heart rate is the easiest to work with:

1. **It needs the least physiology.** The key fact is simple: two sensors measuring the same heartbeat should agree. No drug or disease knowledge is needed.
2. **Almost every case has it.** The patient monitor (Solar 8000M) recorded all 6,388 operations, and the raw waveforms (TramRac-4A / SNUADC) exist for 99% of them.
3. **No clock alignment.** Both heart rates come from the same monitor every 2 seconds, so they already share a timeline.
4. **Plenty of data.** There's a comparison every few seconds for the whole operation, which gives thousands of labelled windows.
5. **The noise is easy to see.** The paper itself names the main noise types, and most failures are visible in a chart, which suits vision-capable LLMs.
6. **The labels can be checked.** The ground truth comes from rules you can audit rather than from clinical opinion.

### Why not the other three

| Quantity | Problem |
|---|---|
| Blood pressure | The cuff reads only every few minutes, and continuous pressure exists only for patients with an arterial line |
| Oxygen saturation | The second source (Vigilance II) covers only 64 cases |
| Breathing rate | The ventilator's reported rate may just be its setting, which takes clinical knowledge to interpret, and patients under spinal anaesthesia or sedation had no ventilator |

## Watch out for

- **Circular labels.** The automatic labels come from the heart-rate *numbers*, so show the LLM mainly the *waveforms*. Otherwise it can just copy the rule. Report final results only on the human-checked subset.
- **Leakage.** Split the data by `subjectid`, so the same patient never appears in both training and test data.
- **Track names.** Probably `Solar8000/HR`, `Solar8000/PLETH_HR`, `SNUADC/ECG_II` and `SNUADC/PLETH`. Confirm them against Supplementary file 1 or the track list (https://api.vitaldb.net/trks) before you build anything.
- **Novelty.** No search of the wider literature has been done yet. Check Google Scholar for "VitalDB artifact", "VitalDB signal quality" and "VitalDB preprocessing" before calling this a new gap.
- **Generalisation.** All the data comes from one hospital, and almost all patients are Asian. Name this in the limitations.

## Data access

- Full download: Open Science Framework, https://doi.org/10.17605/OSF.IO/DTC45 (103.4 GB)
- Python package: `pip install vitaldb`, e.g. `vitaldb.load_case(caseid, ['Solar8000/HR', 'Solar8000/PLETH_HR'], 1)`
- Web API: https://api.vitaldb.net/cases, https://api.vitaldb.net/trks, https://api.vitaldb.net/{tid}
- Example code: https://doi.org/10.5281/zenodo.6321522
