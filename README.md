[# retail-review-analyzer
AI app that analyses retail customer reviews for sentiment and complaint themes, built with Gemini API and Streamlit.
]
(https://retail-review-analyzer-chandra.streamlit.app/)

An AI tool that reads retail customer reviews, tags each with sentiment and a complaint theme, and shows what to fix first.

<img width="2880" height="1800" alt="app-screenshot" src="https://github.com/user-attachments/assets/d8fa2b36-d165-45be-96de-b44deb931ab6" />
<img width="1452" height="570" alt="app-screenshot2" src="https://github.com/user-attachments/assets/a0f8da49-3d29-4023-a370-8ca1c9e24805" />

## The problem
Retail teams receive thousands of reviews but read only a fraction. Complaints about delivery, sizing or refunds stay hidden until ratings drop.

## How it works
1. Upload a CSV of reviews (or use the sample data)
2. All reviews go to Google Gemini in **one batched request**, which returns structured JSON
3. The app shows % negative reviews, top complaint themes and a downloadable tagged file

## Product decisions I made
- **Model choice:** checked the free-tier limits and chose Gemini 3.5 Flash Lite (500 requests/day) over larger models (20/day). A lightweight model fits a high-volume classification task.
- **Resilience:** the app discovers available models at runtime after a hard-coded model name was retired (404 error).
- **Security:** the API key is stored in Streamlit secrets, never in code.
- **Cost:** batching all reviews into one call keeps usage within the free tier.

## What I'd improve next (v2 backlog)
- Handle ties in "top complaint" (currently picks alphabetically)
- Detect mixed/neutral sentiment more accurately for 3-star reviews
- Allow multiple themes per review
- Sort charts by volume
- Add an evaluation set: compare AI tags against human labels to measure accuracy

## Tech
Python · Streamlit · Google Gemini API · pandas · GitHub · Streamlit Community Cloud
