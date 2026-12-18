# Why do the ECG and pulse oximeter disagree?

A 12-question evaluation of whether a vision LLM can explain a mismatch between two heart monitors.

The ECG measures the heart's electrical activity. The pulse oximeter (PPG) measures the pulse of blood in the finger. Their rates normally agree. When the ECG rate is higher, or the pulse rate disappears, a clinician has to work out why.

| Code | Cause | Questions |
|---|---|---|
| 1 | PPG sensor misplaced or unresponsive | w03, w05, w11 |
| 2 | Irregular heart rhythm, so some beats give no detectable pulse | w01, w06, w10 |
| 3 | Poor blood flow to the hand | w02, w07, w09 |
| 4 | ECG noise, so the ECG rate is wrong | w04, w08, w12 |

## Results

| Model | Correct | Sensor | Rhythm | Blood flow | ECG noise |
|---|---|---|---|---|---|
| Haiku | 5/12 (42%) | 1/3 | 3/3 | 0/3 | 1/3 |
| Sonnet | not run | | | | |
| Opus | not run | | | | |

Haiku chose "irregular rhythm" for 8 of the 12 questions, so its 3/3 there does not show that it recognises irregular rhythms.

Guessing one code for every question scores 3/12 (25%).

## Method

1. **Data.** Real recordings from surgery in [VitalDB](https://vitaldb.net/dataset/). Each question is a different patient.
2. **Finding windows.** 485 cases were scanned for stretches of at least 10 s during surgery where the ECG rate was more than 15 beats/min above the pulse rate, or the pulse rate was missing. Clear examples of each cause were then picked by eye.
3. **Labels.** The arterial line shows independently whether each heartbeat produced a pulse. It was used for labelling and is never shown to the model.

| Code | What the label is based on |
|---|---|
| 1 | Arterial pulses continue; strong PPG pulses beforehand, then a sudden flat trace |
| 2 | Irregular or premature ECG beats; the arterial line also misses or weakens those beats |
| 3 | One arterial pulse per beat; PPG pulses present but tiny; low pressure or a vasopressor running |
| 4 | Arterial line and PPG are regular and agree; visible noise on the ECG |

   The code 3 pulses are faint, so they were also measured. In w02, w07 and w09 the PPG repeats at the ECG rate (88, 94 and 99.5 against 88, 94 and 100 per minute) and follows the arterial line (correlation 0.94, 0.80 and 0.94). The flat stretch in w11, a code 1 window, does neither (133.5 against 62, correlation 0.44).

4. **Question.** The model sees one image (both rates over 2 minutes, plus 20 s of ECG and PPG) and [one prompt](eval/prompt.md). It picks a code.

## Run it

1. In the Claude app, open a new incognito chat for each image and each model.
2. Attach one image from `eval/images/` and paste the text of `eval/prompt.md`.
3. Paste the one-line reply into `eval/results/opus.jsonl`, `sonnet.jsonl` or `haiku.jsonl`.
4. Score: `uv run python src/latchbio_submission/score.py`

To redraw the images: `uv run python src/latchbio_submission/build.py final`. To repeat the search: `build.py scan`, which writes `data/cache/candidates.csv`.

`eval/review/` holds the same windows **with the answers**, the arterial line and 8 minutes of PPG. Do not show these to a model.

## Limits

- **Small.** One answer moves accuracy by about 8 points, so small gaps between models mean nothing. Each model sees each question once.
- **Labels are not clinically confirmed.** They were assigned by an AI assistant from the waveforms. Code 3 is the weakest: it is a proxy for poor blood flow, not a diagnosis.
- **Clear examples only.** Ambiguous windows were left out, so scores will be higher than on typical mismatches.
- **Partial shortcut.** The pulse rate is missing in all code 1 and 3 windows and present in all code 2 and 4 windows. That alone narrows four choices to two.
- **Not always a spike.** In codes 1 and 3 the ECG rate stays steady and the pulse rate disappears.
- **App, not API.** The Claude app adds its own system prompt, so API results may differ.

## Data source

Lee, H.-C. et al. VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Scientific Data* 9, 279 (2022). https://doi.org/10.1038/s41597-022-01411-5. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The images in `eval/` are plots made from this data.
