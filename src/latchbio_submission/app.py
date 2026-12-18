"""Results viewer. Run from the repo root: `uv run streamlit run src/latchbio_submission/app.py --server.address localhost`"""

from pathlib import Path

import pandas as pd
import streamlit as st
from figures import draw, draw_choices
from pdf import build_pdf
from score import CAUSES, read_replies

st.set_page_config(page_title="ECG vs PPG eval", layout="wide")
TITLE = "Why do the ECG and pulse oximeter disagree?"
st.title(TITLE)
export = st.container()  # filled once every exported section exists

SHOW = {"heading": st.header, "text": st.markdown, "caption": st.caption, "figure": st.pyplot, "table": st.table}
exported = []


def show(kind, content):
    """Show a section in the app and record it for the PDF."""
    exported.append((kind, content))
    SHOW[kind](content)


labels = pd.read_csv("eval/labels.csv").set_index("id")
replies = {}
for file in sorted(Path("eval/results").glob("*.jsonl")):
    model = file.stem.capitalize()
    found, problems = read_replies(file, labels.index)
    if found:
        replies[model] = found
    else:
        st.info(f"{model}: no results yet")
        exported.append(("text", f"**{model}:** no results yet"))
    if problems:
        st.warning(f"{model}: " + "; ".join(problems))
        exported.append(("text", f"**{model}:** " + "; ".join(problems)))
if not replies:
    st.stop()

# One column per model, one row per question. Missing answers count as wrong.
given = pd.DataFrame({m: [r.get(i, {}).get("cause") for i in labels.index] for m, r in replies.items()}, index=labels.index)
correct = given.eq(labels.cause, axis=0)
confidence = pd.DataFrame({m: pd.to_numeric(pd.Series({i: r.get(i, {}).get("confidence") for i in labels.index}), errors="coerce") for m, r in replies.items()})


def name(cause):
    return "no answer" if pd.isna(cause) else f"{int(cause)} = {CAUSES[int(cause)]}"


ranked = correct.mean().sort_values(ascending=False, kind="stable").index
scores = ", ".join(f"**{m} {correct[m].sum()}/{len(labels)} ({correct[m].mean():.0%})**" for m in ranked)
passes = correct.groupby(labels.cause).sum().sum(axis=1)
attempts = labels.cause.value_counts() * len(ranked)
per_cause = ", ".join(f"{CAUSES[c]} {passes[c]}/{attempts[c]}" for c in passes.sort_values(ascending=False, kind="stable").index)

# The discussion and conclusions are fixed text. Rewrite them if the labels or replies change.
show("heading", "Overview")
show(
    "text",
    f"""
**Background.** The ECG records the heart's electrical activity, and the pulse oximeter (PPG) records the pulse of blood in the finger. Both follow the heartbeat, so their rates should agree. When they don't, a sensor may have failed or the patient may need attention, and a clinician has to work out which.

**Research question.** Can a Large Language Model (LLM) identify why the ECG and the pulse oximeter disagree, using only an image of the two signals?

**Method.** We selected {len(labels)} recordings from surgery, each from a different patient, from the open VitalDB dataset. Each recording was evaluated by three independent LLM: Haiku 5.5, Sonnet 5.5, and Opus 5.5 all at medium thinking effort. In each one the ECG rate was higher than the pulse rate, or the pulse rate was missing. The models chose between four causes: a PPG sensor fault, an irregular heart rhythm, poor blood flow to the hand, or ECG noise. The correct answers were set using a separate pressure sensor inside an artery, which the models did not see. Each model answered each question once, in a new chat, with the same prompt.

**Results.** Questions answered correctly: {scores}. Giving the same answer every time would score {labels.cause.value_counts(normalize=True).max():.0%}. Correct answers by cause, all models combined: {per_cause}.

**Discussion.** Sonnet and Opus recognised every sensor fault and every case of ECG noise, while Haiku often chose irregular rhythm regardless of the cause. Poor blood flow was the main weakness of all three models, usually mistaken for a sensor fault or an irregular rhythm. Mistaking poor blood flow for a sensor fault matters most, because it could lead staff to adjust the sensor instead of checking the patient.
Sonnet scored higher than Opus, although Opus is marketed as the more capable model. The gap comes from a single question (w02, poor blood flow); their other 11 answers were identical. There are two likely explanations. First, perception: Sonnet noticed tiny pulses in the almost flat PPG, while Opus reported no pulse and chose a sensor fault. Second, chance: Sonnet's confidence in that answer was only 40 out of 100, and with one attempt per question a repeat run could reverse the gap.

**Conclusions.** This approach shows a preliminary evaluation benchmark among Claude's three models: Haiku, Sonnet and Opus, laying the groundwork for future work on AI assistants for clinicians. The benchmark is small, hence its results should be interpreted with caution.
""",
)

show("heading", "Results")
show("figure", draw(labels, correct, confidence))
show(
    "caption",
    "**Figure 1: Benchmark performance by model.** "
    "**A,** Pass rate, defined as the share of questions for which the model chose the correct cause. Boxes give the percentage and the number of questions passed. "
    "Error bars are 95% Student-t intervals with the question as the sampling unit, cut off at 0% and 100%. "
    "The dashed line marks the pass rate obtained by giving the same answer to every question. "
    "**B,** Confidence stated by the model with each answer, on a scale from 0 to 100. Each dot is one answer: filled dots are correct, open dots are incorrect, and equal values are stacked. "
    "Vertical lines and the numbers on the right give the mean of each group. "
    "**C,** Pass rate for each combination of model (rows) and correct cause (columns), in percent. Darker cells indicate higher pass rates. "
    "**D,** Outcome of each question, grouped by correct cause. Each column is one question, identified by the ID below it. Filled squares are passed, outlined squares are failed. "
    "In all panels, models are ordered by overall pass rate, and unanswered questions count as failed."
)
exported.append(("heading", "Limits to keep in mind"))
with st.expander("Limits to keep in mind"):
    show(
        "text",
        f"""
- **Small:** one answer moves a model's pass rate by about {100 / len(labels):.0f} points, and each model saw each question once. Differences between models may be chance.
- **Labels are not clinically confirmed.** An AI assistant assigned them from the waveforms, using an arterial line the models never saw. Poor blood flow is the least certain.
- **Faint pulses:** in the blood flow questions the PPG pulses are hard to see in the image, so a wrong answer may reflect eyesight rather than reasoning.
- **Clear examples only:** ambiguous recordings were left out, so real mismatches would be harder.
- **Partial shortcut:** the pulse rate disappears in every sensor and blood flow question, and never in the others. That alone narrows four choices to two.
"""
    )

show("heading", "Which cause each model chose")
show("figure", draw_choices(labels, given[ranked]))
show(
    "caption",
    "**Figure 2: Chosen cause against correct cause.** Each grid shows one model. Rows give the correct cause and columns give the cause the model chose. "
    "Numbers count questions, darker cells indicate higher counts, and blank cells are zero. "
    "Outlined cells on the diagonal are correct answers; cells off the diagonal are errors, with the column showing which cause was chosen instead. "
    "Unanswered questions are not shown."
)

show("heading", "Every answer")
table = pd.DataFrame({"Correct cause": labels.cause.map(name)})
for model in replies:
    table[model] = ["✅ " if ok else "❌ " for ok in correct[model]] + given[model].map(name)
show("table", table)
show(
    "caption",
    "**Table 1: Answers to every question.** Each row is one question, identified by its ID. The second column gives the correct cause, and the remaining columns give the cause chosen by each model. "
    "✅ marks an answer that matches the correct cause and ❌ marks one that does not. Numbers before the cause names are the answer codes used in the prompt."
)

export.download_button("Export to PDF", data=lambda: build_pdf(TITLE, exported), file_name="ecg-ppg-eval.pdf", mime="application/pdf")

# Not exported: this section depends on the question chosen.
st.header("Look at one question")
question = st.selectbox("Question", labels.index)
st.image(f"eval/images/{question}.png")
st.caption(
    f"**Figure 3: Recording shown to the models for question {question}.** "
    "**Top,** heart rate from the ECG (red) and pulse rate from the PPG (blue) over 2 minutes. Gaps indicate that the monitor reported no value. The shaded area marks the 20 seconds shown in the panels below. "
    "**Middle,** ECG waveform, lead II. "
    "**Bottom,** PPG waveform over the same 20 seconds. The vertical axis covers the patient's usual range during surgery and has no physical unit. "
    "The text below the figure gives the correct cause with the reason for the label, followed by each model's answer, its stated confidence (0 to 100) and its evidence, quoted in full."
)
st.markdown(f"**Correct cause: {name(labels.cause[question])}.** {labels.reason[question]}")
for column, model in zip(st.columns(len(replies)), replies):
    reply = replies[model].get(question, {})
    column.subheader(model)
    column.write(table.loc[question, model])
    column.write(f"Confidence: {reply.get('confidence', '-')}")
    column.write(reply.get("evidence", ""))
