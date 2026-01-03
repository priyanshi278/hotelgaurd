def calculate_risk(data):
    """
    data dictionary must contain:
    {
        "maps_found": bool,
        "has_url": bool,
        "fake_review_prob": float   # 0.0 to 1.0
    }
    """

    risk_score = 0
    reasons = []

    # 1️⃣ Google Maps check (strong signal)
    if not data.get("maps_found", False):
        risk_score += 40
        reasons.append("Hotel not found on Google Maps")

    # 2️⃣ Official website / URL check
    if not data.get("has_url", False):
        risk_score += 20
        reasons.append("No official hotel website found")

    # 3️⃣ Fake review probability (ML-based)
    fake_prob = data.get("fake_review_prob", 0.0)

    if fake_prob > 0.25:
        risk_score += 25
        reasons.append("Review patterns look unnatural")


    elif fake_prob > 0.4:
        risk_score += 20
        reasons.append("Some reviews look suspicious")

    # 4️⃣ Final risk level
    if risk_score >= 60:
        risk_level = "HIGH"
    elif risk_score >= 30:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "reasons": reasons
    }
