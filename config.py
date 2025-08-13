# config.py
from dotenv import load_dotenv
import os

# Load .env from project folder
load_dotenv()

# Hugging Face model & token
MODEL = os.getenv("MODEL", "mrm8488/bert-tiny-finetuned-sms-spam-detection")
HF_TOKEN = os.getenv("HF_TOKEN")  # must be set in .env

# Decision thresholds
MODEL_CONF_HIGH = float(os.getenv("MODEL_CONF_HIGH", "0.90"))  # auto-flag if >= this
MODEL_CONF_MED = float(os.getenv("MODEL_CONF_MED", "0.70"))   # model leaning spam if >= this

# Trusted domains - comma separated in .env, trimmed
_TRUSTED = os.getenv("TRUSTED_DOMAINS", "")
TRUSTED_DOMAINS = {d.strip().lower() for d in _TRUSTED.split(",") if d.strip()}

# Heuristics
SUSPICIOUS_KEYWORDS = [
    "urgent", "verify", "password", "account", "login", "click", "bank", "prize",
    "winner", "congrat", "update", "credential", "ssn", "social security",
    "limited time", "wire transfer", "transfer", "payment required"
]
