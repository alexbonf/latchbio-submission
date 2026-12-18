# Can an LLM explain why the ECG and pulse oximeter disagree?
Please, find the full working repository at: https://github.com/alexbonf/latchbio-submission
- SUBMISSION.MD
- Results.pdf

## 1. Chosen dataset and scientific question

**Dataset.** [VitalDB](https://vitaldb.net/dataset/) is an open dataset of vital signs recorded during 6,388 non-cardiac surgeries (6,090 patients) at Seoul National University Hospital. Its signals are not cleaned, so real sensor failures are still in the recordings. I used this subset:

| Signal | Use |
|---|---|
| ECG waveform and heart rate | Shown to the models |
| Pulse oximeter (PPG) waveform and pulse rate | Shown to the models |
| Arterial line waveform and pressure, vasopressor infusion rates | Used only to set the correct answers |

**Background.** The ECG measures the electrical impulses of the heart. The PPG, recorded by the pulse oximeter, measures how much light the tissue absorbs, usually at the finger, which changes as each heartbeat pushes blood through it. Both follow the heartbeat, so their rates should agree. If one changes and the other does not, a sensor may be faulty or the patient may need attention, and a clinician should investigate.

**Scientific question.** Can an LLM identify why the two signals disagree, using only an image of them? Given the time available, I tested one direction: the ECG rate is higher than the pulse rate, or the pulse rate disappears. There are four possible causes:

1. **PPG sensor** misplaced or unresponsive
2. **Irregular heart rhythm**, such as atrial fibrillation or premature beats, where some beats give no detectable pulse
3. **Poor blood flow to the hand**, often due to cold, low blood pressure or drugs that narrow blood vessels
4. **ECG noise**, such as interference from electrical surgical tools or movement, which makes the ECG rate falsely high

## 2. Scientific analysis and interpretation

**Finding disagreements.** A script written with Claude scanned 485 cases: those with a preoperative arrhythmia or a vasopressor infusion, plus 300 chosen at random. It looked for stretches of at least 10 seconds during surgery where the ECG rate was more than 15 beats/min above the pulse rate, or the pulse rate was missing. It found 4,358 stretches in 308 cases.

**Setting the cause.** The arterial line shows whether each heartbeat produced a pulse, independently of the PPG. Claude compared the waveforms of a shortlist and selected 12 clear examples, three per cause, each from a different patient:

| Cause | Arterial line | Other evidence |
|---|---|---|
| PPG sensor | Pulses continue | Strong PPG pulses, then a sudden flat trace |
| Irregular rhythm | Weak or missing pulses after some beats | Irregular or premature beats on the ECG |
| Poor blood flow | One pulse per beat | Tiny PPG pulses, with low pressure or a vasopressor running |
| ECG noise | Regular, and agrees with the PPG | Visible noise on the ECG |

**Interpretation**

- **A flat PPG does not prove a sensor fault.** The trace can also go flat or turn into noise after weak pulses. A sensor fault was therefore labelled only when strong pulses came first.
- **The faint pulses are real.** In the three blood flow recordings, the PPG repeats at the ECG rate (within 1 beat/min) and follows the arterial line (correlation 0.80 to 0.94). A flat stretch from a sensor fault, used as a control, does neither (correlation 0.44).

![Recording w02 with its label and arterial line](eval/review/w02.png)

***Figure 1: Example of poor blood flow (w02), as used for labelling.** From top to bottom: heart rate, pulse rate and mean arterial pressure over 2 minutes; ECG; arterial line; PPG; and PPG over 8 minutes. Shaded areas mark the 20 seconds shown in the middle panels. The models saw only the two rates, the ECG and the 20-second PPG.*

## 3. LLM evaluation, grading rule and testing results

**Evaluation.** Each question is one image showing both rates over 2 minutes and 20 seconds of ECG and PPG. The models choose one cause and give a confidence (0 to 100) and one sentence of evidence. Claude Sonnet, Opus and Haiku each answered every question once in the Claude app, in a new chat each time, with the same [prompt](#prompt).

**Grading rule.** An answer passes only if it matches the [answer key](eval/labels.csv) exactly. Missing or invalid answers fail, and only the first answer to a question counts. Confidence and evidence are recorded but not graded.

**Testing the grader.** On made-up answer files, the grader gave the expected scores: 12/12 when every answer was correct, and 3/12 when the same cause was given every time. It also reported broken, repeated, unknown and missing answers.

**Results**

![Pass rate, confidence, pass rate by cause and result of every question](eval/figures/performance.png)

***Figure 2: Benchmark performance by model.** **A,** Share of questions passed, with 95% Student-t intervals across questions. The dashed line marks the score for giving the same answer every time. **B,** Stated confidence of each answer: filled dots are correct, open dots are incorrect, and vertical lines are averages. **C,** Percentage passed for each model and cause. **D,** Result of each question: filled squares passed, outlined squares failed.*

- **Sonnet and Opus separate most causes.** Both recognised every sensor fault and every case of ECG noise.
- **Poor blood flow is the main failure**, with 1 correct answer in 9. It was usually mistaken for a sensor fault, which could lead staff to adjust the sensor instead of checking the patient.
- **Sonnet's lead over Opus is one question (w02).** Sonnet noticed the tiny pulses and Opus did not. Sonnet's confidence was only 40, so chance is also a plausible explanation.
- **Haiku defaults to irregular rhythm.** It chose it for 8 of 12 questions, so its 3/3 on that cause does not show that it recognises it.

**Limitations**

- **Size:** with 12 questions and one attempt each, the models cannot be ranked.
- **Answer key:** Claude assigned the labels, no clinician confirmed them, and the tested models are from the same family. Poor blood flow is the least certain label.
- **Visibility:** the blood flow pulses are very small in the images, so those questions may test eyesight more than reasoning.
- **Shortcut:** the pulse rate disappears only in sensor and blood flow questions, which narrows four choices to two.
- **Selection:** only clear examples from one hospital were used, so real cases would be harder.

**Next steps.** Enlarge the PPG panel, remove the shortcut, have a clinician confirm the labels, and run more questions with repeated attempts.

## 4. Model results

![Chosen cause against correct cause for each model](eval/figures/choices.png)

***Figure 3: Chosen cause against correct cause.** Each grid shows one model. Numbers count questions, and blank cells are zero. Outlined cells are correct answers; all other cells are errors.*

The full results report, including the answer each model gave to every question, is in [Results.pdf](Results.pdf). The raw replies, with each model's evidence, are in [eval/results/](eval/results/). To explore them interactively, run:

```
uv run streamlit run src/latchbio_submission/app.py --server.address localhost
```

## 5. Work Disclosure
This paragraph addresses the separation of work between human and LLMs for the assessment:
**Human (personal) work**
- Dataset Investigation
- Formulation of the research question
- Conceptualization of the evaluation criteria
- Preparation of the model ouptut (Opus, Sonnet, Haiku)
- Results presentation
- Check, review and editing of SUBMISSION.md

**LLM work (Claude Opus 5.5)**
- Initial brainstorming about research gaps
- Analysis and plotting code
- Prompt generation
- Creation and editing of the repository
- Production of the working code and streamlit interface

## 6. Prompt

```
You are reviewing a monitor recording from a patient under anaesthesia. The
attached image has an ID in its title (for example w01) and three panels:
- Top: heart rate from the ECG and pulse rate from the pulse oximeter (PPG),
  over 2 minutes. The shaded area marks the 20 seconds shown below. A gap in a
  line means the monitor reported no value.
- Middle: the ECG waveform (lead II) for those 20 seconds.
- Bottom: the PPG waveform for the same 20 seconds. Its vertical axis is set to
  that patient's usual range during surgery. It has no physical unit.

The monitor may delay the PPG relative to the ECG. Do not treat a constant delay
between them as abnormal. When the monitor cannot find a pulse, it may
temporarily replace the PPG with a flat line or a band of noise.

In this recording the ECG heart rate is higher than the pulse rate, or the pulse
rate is missing. Choose the single most likely cause:

1 = PPG sensor misplaced or unresponsive
2 = Irregular heart rhythm, with some heartbeats not producing a detectable pulse
3 = Poor blood flow to the hand, with the sensor still correctly attached
4 = ECG noise or artifact, so the ECG heart rate is wrong

Use only what you can see in the image, without tools or web search. Always
choose one cause, even if you are unsure.

Reply with only one line of JSON, in this format:

{"id": "<image ID>", "cause": <1, 2, 3 or 4>, "confidence": <0 to 100>, "evidence": "<one sentence on what you saw>"}
```

## 7. Full Results


