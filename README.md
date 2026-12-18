# Why do the ECG and pulse oximeter disagree?

The ECG and the pulse oximeter (PPG) both track the heartbeat, so their rates should agree. When the ECG rate is higher, or the pulse rate disappears, a clinician has to work out why. This project tests whether Claude Opus, Sonnet and Haiku can do it from an image.

**Task:** 12 real recordings from surgery ([VitalDB](https://vitaldb.net/dataset/)), each from a different patient. For each one, the model picks one of four causes:

| Code | Cause | How the correct answer was set |
|---|---|---|
| 1 | PPG sensor misplaced or unresponsive | Strong PPG pulses, then a sudden flat trace; arterial pulses continue |
| 2 | Irregular heart rhythm | Irregular or early beats that give a weak or no pulse in the arterial line |
| 3 | Poor blood flow to the hand | Tiny PPG pulses at the ECG rate, with low pressure or a vasopressor running |
| 4 | ECG noise | Visible ECG noise; arterial line and PPG agree |

The arterial line, a separate pressure sensor inside an artery, was used only to set the answers. The models never saw it.

## See the results

```
uv run streamlit run src/latchbio_submission/app.py
```

## Read the results

- **Pass rate:** share of questions answered correctly. Giving the same answer every time scores 25%.
- **Error bars:** 95% confidence intervals. If they overlap widely, the difference between models may be chance.
- **Confidence:** useful only if it is clearly lower when the model is wrong.
- **Chosen against correct cause:** outlined squares are correct; the others show which causes a model confuses.

## Limits

- **Small:** 12 questions, one attempt each. One answer is worth about 8 points.
- **Unconfirmed answers:** an AI assistant set them from the waveforms, without a clinician. Code 3 is the least certain.
- **Faint pulses:** in code 3 the PPG pulses are hard to see in the image, so a wrong answer may reflect eyesight rather than reasoning.
- **Shortcut:** the pulse rate disappears only in codes 1 and 3, which narrows four choices to two.
- **Clear examples only:** real cases would be harder.

## Files

| Path | Contents |
|---|---|
| `eval/images/`, `eval/prompt.md` | What the models saw |
| `eval/results/` | Model replies, collected by hand in the Claude app, one new chat per image |
| `eval/labels.csv`, `eval/review/` | Correct answers, and plots to check them. Do not show these to a model |
| `src/latchbio_submission/` | `app.py` shows the results; `build.py final` redraws the images |

Data: Lee, H.-C. et al. *Scientific Data* 9, 279 (2022), https://doi.org/10.1038/s41597-022-01411-5, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The images are plots made from this data.
