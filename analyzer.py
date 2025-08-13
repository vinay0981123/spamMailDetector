# analyzer.py
from typing import Dict, Any
from hf_client import query_hf, extract_predictions
from heuristics import find_urls, find_suspicious_keywords
from urllib.parse import urlparse
from config import TRUSTED_DOMAINS, MODEL_CONF_HIGH, MODEL_CONF_MED

def _is_trusted_domain(urls):
    for u in urls:
        try:
            netloc = urlparse(u).netloc.lower().split(":")[0]
            if netloc in TRUSTED_DOMAINS:
                return True
            # check subdomain matches: e.g., sub.example.com endswith example.com
            for td in TRUSTED_DOMAINS:
                if netloc.endswith("." + td):
                    return True
        except Exception:
            continue
    return False

def analyze_text(subject: str, body: str) -> Dict[str, Any]:
    text = (subject or "").strip() + "\n\n" + (body or "").strip()
    raw = query_hf(text)
    if isinstance(raw, dict) and raw.get("error"):
        return {"error": raw.get("error"), "raw": raw}

    preds = extract_predictions(raw)
    if not preds:
        return {"error": "No label found in model response.", "raw": raw}

    best = max(preds, key=lambda x: x.get("score", 0.0))
    label = best.get("label", "")
    confidence = float(best.get("score", 0.0))

    # Map to human label
    if label == "LABEL_1":
        human_label = "Phishing / Spam"
    elif label == "LABEL_0":
        human_label = "Likely Safe"
    else:
        if label.lower() in ("spam", "phish", "phishing"):
            human_label = "Phishing / Spam"
        else:
            human_label = label

    # Heuristics
    urls = find_urls(text)
    suspicious_keywords = find_suspicious_keywords(text)
    heur = {"num_urls": len(urls), "suspicious_keywords": suspicious_keywords}

    # Decision logic (ensemble of model + heuristics + whitelist)
    trusted = _is_trusted_domain(urls)
    has_urls = len(urls) > 0
    has_suspicious_keywords = len(suspicious_keywords) > 0

    # Interpret model label boolean
    if label.lower().startswith("label_"):
        is_model_spam = (label == "LABEL_1" and confidence >= MODEL_CONF_MED)
    else:
        is_model_spam = ("spam" in label.lower() or "phish" in label.lower()) and confidence >= MODEL_CONF_MED

    flag = False
    reasons = []

    # 1) Very high model confidence always flags (unless explicitly trusted? still flag if truly malicious)
    if confidence >= MODEL_CONF_HIGH and (is_model_spam or "phish" in human_label.lower()):
        flag = True
        reasons.append(f"High model confidence ({confidence:.1%}).")

    # 2) Model leaning spam AND heuristics show risk -> flag (unless trusted)
    elif is_model_spam and (has_urls or has_suspicious_keywords):
        if trusted:
            reasons.append("Model indicates spam but a trusted domain was found — treated as likely safe.")
            flag = False
        else:
            flag = True
            reasons.append("Model indicates spam and heuristics (URLs/keywords) present.")

    # 3) Heuristics-only suspicious (URLs + keywords) -> flag (unless trusted)
    elif has_urls and has_suspicious_keywords:
        if trusted:
            reasons.append("URLs + suspicious keywords present but domain is trusted — treated as likely safe.")
            flag = False
        else:
            flag = True
            reasons.append("URLs and suspicious keywords present; model not decisive but heuristics suggest risk.")

    else:
        reasons.append("No strong evidence of phishing (model and heuristics not decisive).")

    return {
        "label": human_label,
        "confidence": confidence,
        "urls": urls,
        "heuristics": heur,
        "trusted": trusted,
        "flagged": flag,
        "reasons": reasons,
        "raw": raw
    }
