"""Results viewer. Run from the repo root: `uv run streamlit run src/latchbio_submission/app.py --server.address localhost`"""

from pathlib import Path

import pandas as pd
import streamlit as st
from figures import draw, draw_choices
from score import CAUSES, read_replies

st.set_page_config(page_title="ECG vs PPG eval", layout="wide")
st.title("Why do the ECG and pulse oximeter disagree?")

labels = pd.read_csv("eval/labels.csv").set_index("id")
st.write(
    "When the ECG heart rate is higher than the pulse oximeter (PPG) rate, or the pulse rate disappears, a clinician has to work out why. "
    f"Each model saw {len(labels)} real recordings from surgery and chose one of {len(CAUSES)} causes for each."
)

replies = {}
for file in sorted(Path("eval/results").glob("*.jsonl")):
    model = file.stem.capitalize()
    found, problems = read_replies(file, labels.index)
    if found:
        replies[model] = found
    else:
        st.info(f"{model}: no results yet")
    if problems:
        st.warning(f"{model}: " + "; ".join(problems))
if not replies:
    st.stop()

# One column per model, one row per question. Missing answers count as wrong.
given = pd.DataFrame({m: [r.get(i, {}).get("cause") for i in labels.index] for m, r in replies.items()}, index=labels.index)
correct = given.eq(labels.cause, axis=0)
confidence = pd.DataFrame({m: pd.to_numeric(pd.Series({i: r.get(i, {}).get("confidence") for i in labels.index}), errors="coerce") for m, r in replies.items()})


def name(cause):
    return "no answer" if pd.isna(cause) else f"{int(cause)} = {CAUSES[int(cause)]}"


st.header("Results")
st.pyplot(draw(labels, correct, confidence))
st.caption(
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
with st.expander("Limits to keep in mind"):
    st.markdown(
        f"""
- **Small:** one answer moves a model's pass rate by about {100 / len(labels):.0f} points, and each model saw each question once. Differences between models may be chance.
- **Labels are not clinically confirmed.** An AI assistant assigned them from the waveforms, using an arterial line the models never saw. Poor blood flow is the least certain.
- **Clear examples only:** ambiguous recordings were left out, so real mismatches would be harder.
- **Partial shortcut:** the pulse rate disappears in every sensor and blood flow question, and never in the others. That alone narrows four choices to two.
"""
    )

st.header("Which cause each model chose")
# Same model order as the results figure: best first.
best_first = correct.mean().sort_values(ascending=False, kind="stable").index
st.pyplot(draw_choices(labels, given[best_first]))
st.caption(
    "**Figure 2: Chosen cause against correct cause.** Each grid shows one model. Rows give the correct cause and columns give the cause the model chose. "
    "Numbers count questions, darker cells indicate higher counts, and blank cells are zero. "
    "Outlined cells on the diagonal are correct answers; cells off the diagonal are errors, with the column showing which cause was chosen instead. "
    "Unanswered questions are not shown."
)

st.header("Every answer")
table = pd.DataFrame({"Correct cause": labels.cause.map(name)})
for model in replies:
    table[model] = ["✅ " if ok else "❌ " for ok in correct[model]] + given[model].map(name)
st.table(table)
st.caption(
    "**Table 1: Answers to every question.** Each row is one question, identified by its ID. The second column gives the correct cause, and the remaining columns give the cause chosen by each model. "
    "✅ marks an answer that matches the correct cause and ❌ marks one that does not. Numbers before the cause names are the answer codes used in the prompt."
)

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
