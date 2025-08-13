# hf_client.py
import requests
from typing import Any, Dict, List
from config import HF_TOKEN, MODEL

API_URL = f"https://api-inference.huggingface.co/models/{MODEL}"

HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}

def query_hf(text: str, timeout: int = 20) -> Any:
    """
    Call Hugging Face inference API. Return parsed JSON or dict with "error".
    """
    if not HF_TOKEN:
        return {"error": "No Hugging Face token provided. Put HF_TOKEN in .env"}
    try:
        resp = requests.post(API_URL, headers=HEADERS, json={"inputs": text}, timeout=timeout)
        # Hugging Face may return non-JSON on failure; attempt json()
        try:
            return resp.json()
        except Exception:
            return {"error": f"Non-JSON response: {resp.status_code} - {resp.text}"}
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def extract_predictions(raw: Any) -> List[Dict]:
    """
    Normalize HF outputs to a flat list of dicts like {"label": "...", "score": 0.xx}.
    Handles multiple HF formats.
    """
    preds = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, list):
                for it in item:
                    if isinstance(it, dict) and "label" in it:
                        preds.append(it)
            elif isinstance(item, dict):
                if "label" in item:
                    preds.append(item)
                else:
                    # sometimes dict contains lists
                    for v in item.values():
                        if isinstance(v, list):
                            for it in v:
                                if isinstance(it, dict) and "label" in it:
                                    preds.append(it)
    elif isinstance(raw, dict):
        # error case or nested dicts
        for v in raw.values():
            if isinstance(v, list):
                for it in v:
                    if isinstance(it, dict) and "label" in it:
                        preds.append(it)
    return preds
