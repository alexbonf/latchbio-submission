"""Results viewer. Run from the repo root: `uv run streamlit run src/latchbio_submission/app.py --server.address localhost`"""

from pathlib import Path

import pandas as pd
import streamlit as st
from figures import draw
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


def name(cause):
    return "no answer" if pd.isna(cause) else f"{int(cause)} = {CAUSES[int(cause)]}"


st.header("Results")
st.pyplot(draw(labels, correct))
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
st.caption("Rows are the correct cause, columns are the model's answer. Each cell counts questions.")
for column, model in zip(st.columns(len(replies)), replies):
    column.subheader(model)
    counts = pd.crosstab(labels.cause.map(name).rename("Correct cause"), given[model].map(name).rename("Chosen"))
    columns = [name(c) for c in CAUSES] + (["no answer"] if given[model].isna().any() else [])
    column.table(counts.reindex(columns=columns, fill_value=0))

st.header("Every answer")
table = pd.DataFrame({"Correct cause": labels.cause.map(name)})
for model in replies:
    table[model] = ["✅ " if ok else "❌ " for ok in correct[model]] + given[model].map(name)
st.table(table)

st.header("Look at one question")
question = st.selectbox("Question", labels.index)
st.image(f"eval/images/{question}.png")
st.markdown(f"**Correct cause: {name(labels.cause[question])}.** {labels.reason[question]}")
for column, model in zip(st.columns(len(replies)), replies):
    reply = replies[model].get(question, {})
    column.subheader(model)
    column.write(table.loc[question, model])
    column.write(f"Confidence: {reply.get('confidence', '-')}")
    column.write(reply.get("evidence", ""))
