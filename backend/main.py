from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import pickle
from rules import calculate_risk



import requests

import requests

def check_maps_strong(hotel_name):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        query = hotel_name.replace(" ", "+")
        url = f"https://www.google.com/search?q={query}+address+hotel"
        resp = requests.get(url, headers=headers, timeout=5)

        keywords = ["Address", "Directions", "Reviews"]
        return any(k.lower() in resp.text.lower() for k in keywords)
    except:
        return False
def is_official_url(url):
    """Only accept .com/.org domains not booking.com or other OTAs"""
    if not url:
        return False
    blocked = ["booking.com", "agoda", "expedia", "makemytrip"]
    allowed = [".com", ".org", ".hotel"]  # Optional: only real domains
    return not any(b in url.lower() for b in blocked) and any(a in url.lower() for a in allowed)


# ------------------- Load ML Model -------------------
try:
    with open("vectorizer.pkl", "rb") as f:
        vectorizer = pickle.load(f)
    with open("review_model.pkl", "rb") as f:
        review_model = pickle.load(f)
except Exception as e:
    print("Error loading ML model/vectorizer:", e)
    vectorizer = None
    review_model = None

# ------------------- FastAPI Setup -------------------
app = FastAPI()

# Enable CORS (allow extension to fetch)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------- Request Model -------------------
class AnalyzeRequest(BaseModel):
    hotel_name: str
    reviews: list[str]
    hotel_url: str | None = None

# ------------------- Endpoint -------------------
@app.post("/analyze-hotel")
def analyze_hotel(data: AnalyzeRequest):
    try:
        # --- ML-based fake review probability ---
        fake_probs = []

        if vectorizer and review_model:
            for review in data.reviews:
                vec = vectorizer.transform([review])
                prob = review_model.predict_proba(vec)[0][1]  # prob of being fake
                fake_probs.append(prob)

        avg_fake_prob = sum(fake_probs) / len(fake_probs) if fake_probs else 0.0

        # --- Google Maps check (dummy for now) ---
        # NEW
        maps_found = check_maps_strong(data.hotel_name)
        has_url = is_official_url(data.hotel_url)


        # --- Prepare data for rules ---
        rule_input = {
            "maps_found": maps_found,
            "has_url": has_url,
            "fake_review_prob": avg_fake_prob
        }

        risk_result = calculate_risk(rule_input)

        return {
            "fake_review_probability": float(avg_fake_prob),
            "risk_level": risk_result["risk_level"],
            "reasons": risk_result["reasons"]
        }

    except Exception as e:
        # Never crash; always return JSON
        return {
            "fake_review_probability": 0.0,
            "risk_level": "UNKNOWN",
            "reasons": [str(e)]
        }
