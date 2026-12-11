import json
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

# ---- Settings ----

MAX_REVIEWS = 100               # keeps us inside free limits
THEMES = ["Delivery", "Sizing & Fit", "Product Quality", "Returns & Refunds",
          "Payments", "Customer Support", "App/Website", "Pricing & Offers", "Other"]

st.set_page_config(page_title="Retail Review Analyzer", page_icon="🛍️", layout="wide")
st.title("🛍️ Retail Review Analyzer")
st.caption("Upload customer reviews. AI tags each one with sentiment and a theme, "
           "so you can see what to fix first.")

@st.cache_data(ttl=3600)
def available_models():
    """Ask Google which fast 'Flash' models this API key can use."""
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    skip = ["image", "tts", "audio", "live", "embedding"]
    names = []
    for m in client.models.list():
        name = m.name.replace("models/", "")
        if ("generateContent" in (m.supported_actions or [])
                and "flash" in name and not any(s in name for s in skip)):
            names.append(name)
    return sorted(names, reverse=True)

models = available_models()
if not models:
    st.error("No Flash models are available for this API key.")
    st.stop()
DEFAULT_MODEL = "gemini-3.5-flash-lite"
MODEL = st.sidebar.selectbox(
    "AI model", models,
    index=models.index(DEFAULT_MODEL) if DEFAULT_MODEL in models else 0)
st.sidebar.caption("Flash models are fast and included in the free tier.")


def analyze(reviews):
    """Send all reviews to Gemini in one request and get structured results back."""
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    items = [{"id": i, "review": str(text)} for i, text in enumerate(reviews)]
    prompt = f"""You are a retail customer-experience analyst.
For each review below, return a JSON list. Each item must have:
- "id": the same id as the input
- "sentiment": one of "Positive", "Neutral", "Negative"
- "theme": the main topic, exactly one of {THEMES}
- "summary": the customer's main point in under 12 words
Return exactly one item per review and nothing else.

Reviews:
{json.dumps(items, ensure_ascii=False)}"""
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0),
    )
    result = pd.DataFrame(json.loads(response.text))
    result["id"] = result["id"].astype(int)
    return result.set_index("id")[["sentiment", "theme", "summary"]]


# ---- Step 1: get the reviews ----
uploaded = st.file_uploader("Upload a CSV file with a column named 'review'", type="csv")
use_sample = st.checkbox("Or try it with sample reviews")

df = None
if uploaded is not None:
    df = pd.read_csv(uploaded)
elif use_sample:
    df = pd.read_csv("sample_reviews.csv")

if df is not None:
    if "review" not in df.columns:
        st.error("Your file needs a column named 'review'.")
        st.stop()
    df = df.dropna(subset=["review"]).head(MAX_REVIEWS).reset_index(drop=True)
    st.write(f"Loaded **{len(df)}** reviews.")
    st.dataframe(df)

    # ---- Step 2: analyse with AI ----
    if st.button("Analyze with AI", type="primary"):
        with st.spinner("AI is reading your reviews..."):
            try:
                st.session_state["results"] = df.join(analyze(df["review"].tolist()))
            except Exception as e:
                st.error(f"Something went wrong: {e}")

# ---- Step 3: show insights ----
if "results" in st.session_state:
    out = st.session_state["results"]
    neg = out[out["sentiment"] == "Negative"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Reviews analysed", len(out))
    c2.metric("Negative reviews", f"{len(neg) / len(out):.0%}")
    c3.metric("Top complaint", neg["theme"].mode()[0] if len(neg) else "None")

    st.subheader("What customers complain about")
    st.bar_chart(neg["theme"].value_counts())

    st.subheader("Sentiment breakdown")
    st.bar_chart(out["sentiment"].value_counts())

    st.subheader("Every review, tagged by AI")
    st.dataframe(out)

    st.download_button("Download results as CSV", out.to_csv(index=False),
                       "review_analysis.csv", "text/csv")
