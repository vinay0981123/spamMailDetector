# heuristics.py
import re
from typing import List, Dict
from config import SUSPICIOUS_KEYWORDS

URL_REGEX = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)

def find_urls(text: str) -> List[str]:
    return URL_REGEX.findall(text or "")

def find_suspicious_keywords(text: str) -> List[str]:
    lowered = (text or "").lower()
    found = [kw for kw in SUSPICIOUS_KEYWORDS if kw in lowered]
    return found
