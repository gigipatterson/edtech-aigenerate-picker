"""Sift: which Claude model should an edtech platform use for student explanations?

Streamlit web app version of edtech_aigenerate_picker.ipynb. It uses the saved
Gemini judgments in judged_sample.csv, so no API key is needed.
"""
import pandas as pd
import streamlit as st

PRICES = {   # US$ per million output tokens
    "claude-fable-5": 50, "claude-opus-5": 25, "claude-opus-4-8": 25,
    "claude-opus-4-6": 25, "claude-sonnet-5": 10,
}


class ModelPick:
    """One Claude model's results, used to compare models and make the recommendation."""

    def __init__(self, name, quality, price):
        self.name = name
        self.quality = quality      # average quality score, 0–100
        self.price = price          # US$ per million output tokens

    def quality_per_dollar(self):
        return round(self.quality / self.price, 2)

    def cost_per_million_passages(self, tokens_per_passage=160):
        return round(self.price * tokens_per_passage)


@st.cache_data
def load_data():
    """Loads the 250 passages with Gemini's clarity_score and wrong_claims columns."""
    return pd.read_csv("judged_sample.csv")


def add_scores(data, w_length, w_clarity, w_accuracy):
    """Adds the yes/no checks and a 0–100 quality score using the user's weights."""
    data = data.copy()
    data["pct_off"] = (data["n_words"] - data["target_words"]).abs() / data["target_words"] * 100
    data["on_length"] = data["pct_off"] <= 10
    data["is_clear"] = data["clarity_score"] >= 4
    data["is_error_free"] = data["wrong_claims"] == 0
    total = w_length + w_clarity + w_accuracy
    data["quality"] = (w_length * data["on_length"] + w_clarity * data["is_clear"]
                       + w_accuracy * data["is_error_free"]) / total * 100
    return data


def check_length(data):
    """Q1: % of each model's passages within 10% of the target length."""
    return (data.groupby("model")["on_length"].mean() * 100).round(1)


def rate_clarity(data):
    """Q2: % of each model's passages rated clear (4 or 5)."""
    return (data.groupby("model")["is_clear"].mean() * 100).round(1)


def count_errors(data):
    """Q3: % of each model's passages with no wrong claims."""
    return (data.groupby("model")["is_error_free"].mean() * 100).round(1)


def compare_subjects(data):
    """Q4: quality score by subject and model."""
    return data.pivot_table(index="domain", columns="model", values="quality").round(0)


def pick_best_value(data):
    """Q5: one ModelPick per model, sorted from highest to lowest quality."""
    avg_quality = data.groupby("model")["quality"].mean()
    picks = [ModelPick(name, q, PRICES[name]) for name, q in avg_quality.items()]
    return sorted(picks, key=lambda p: p.quality, reverse=True)


# ---------------------------------------------------------------- page
st.set_page_config(page_title="Sift", page_icon="📚", layout="wide")
st.title("📚 Sift")
st.write("Which Claude model should an educational technology platform use to write "
         "explanations for students? Sift compares five Claude models on 250 passages "
         "rated for clarity and accuracy by Google Gemini.")

data = load_data()

# ---------------------------------------------------------------- sidebar: the user's choices
st.sidebar.header("Your platform's needs")
subjects = sorted(data["domain"].unique())
chosen_subjects = st.sidebar.multiselect("Subjects you teach", subjects, default=subjects)
max_price = st.sidebar.select_slider("Highest price you'll pay ($ per million output tokens)",
                                     options=[10, 25, 50], value=50)
st.sidebar.subheader("How much does each matter?")
w_length = st.sidebar.slider("Right length", 0, 5, 1)
w_clarity = st.sidebar.slider("Clarity", 0, 5, 1)
w_accuracy = st.sidebar.slider("Accuracy", 0, 5, 1)

if not chosen_subjects:
    st.warning("Choose at least one subject in the sidebar.")
    st.stop()
if w_length + w_clarity + w_accuracy == 0:
    st.warning("Give at least one of length, clarity or accuracy a weight above 0.")
    st.stop()

scored = add_scores(data[data["domain"].isin(chosen_subjects)], w_length, w_clarity, w_accuracy)
picks = [p for p in pick_best_value(scored) if p.price <= max_price]

# ---------------------------------------------------------------- recommendation
st.header("Recommendation")
if not picks:
    st.error("No model fits that budget.")
else:
    best = picks[0]
    st.success(f"**Use {best.name}.** Quality {best.quality:.1f}/100 at ${best.price} per "
               f"million output tokens (about ${best.cost_per_million_passages():,} per "
               f"million explanations).")
    st.dataframe(pd.DataFrame([{
        "Model": p.name,
        "Quality (0–100)": round(p.quality, 1),
        "Price ($/M tokens)": p.price,
        "Quality per dollar": p.quality_per_dollar(),
        "Cost per million explanations ($)": p.cost_per_million_passages(),
    } for p in picks]), hide_index=True, width="stretch")
    st.caption(f"Based on {len(scored)} passages in {len(chosen_subjects)} subject(s). "
               "Cost assumes about 160 output tokens per explanation.")

# ---------------------------------------------------------------- the sub-questions
st.header("The details")
tab1, tab2, tab3, tab4 = st.tabs(["Q1 Length", "Q2 Clarity", "Q3 Accuracy", "Q4 Subjects"])
with tab1:
    st.write("% of passages within 10% of the requested word count")
    st.bar_chart(check_length(scored), horizontal=True)
with tab2:
    st.write("% of passages Gemini rated clear (4 or 5 out of 5) for a 10th grader")
    st.bar_chart(rate_clarity(scored), horizontal=True)
with tab3:
    st.write("% of passages with no claims Gemini flagged as wrong")
    st.bar_chart(count_errors(scored), horizontal=True)
with tab4:
    st.write("Quality score (0–100) by subject and model")
    st.dataframe(compare_subjects(scored), width="stretch")
