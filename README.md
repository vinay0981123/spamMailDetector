# AI Phishing Email Detector (Refactored)

A simple educational project for detecting phishing/spam-like emails using a pre‑trained Hugging Face model + lightweight heuristics. Designed for school demonstrations — quick to run, easy to explain, and free to use within Hugging Face’s free tier.

---

## Project overview

* **Goal:** Classify email text (subject + body) as **Likely Safe** or **Phishing / Spam** using a hosted AI model and explainable heuristics.
* **Tech:** Python, Streamlit (UI), Hugging Face Inference API, requests, python-dotenv.
* **Design:** Refactored into small modules for clarity: `config.py`, `hf_client.py`, `heuristics.py`, `analyzer.py`, and `app.py` (UI).

---

## Files

```
phish-detector/
├─ app.py
├─ config.py
├─ hf_client.py
├─ heuristics.py
├─ analyzer.py
├─ requirements.txt
├─ .env.example
└─ README.md
```

---

## Quick setup

1. Copy `.env.example` to `.env` and add your Hugging Face token.
2. (Optional) Edit `TRUSTED_DOMAINS` in `.env` to whitelist domains that should not be flagged.
3. Install dependencies and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

4. Open `http://localhost:8501` in your browser.

**Important:** Restart Streamlit after editing `.env`.

---

## .env example

```
# .env
HF_TOKEN=hf_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
MODEL=mrm8488/bert-tiny-finetuned-sms-spam-detection
TRUSTED_DOMAINS=example-news.com,your-org.com
MODEL_CONF_HIGH=0.90
MODEL_CONF_MED=0.70
```

* `HF_TOKEN`: Your Hugging Face API token (keep secret).
* `TRUSTED_DOMAINS`: Comma-separated list, e.g. `example-news.com,your-org.com`
* `MODEL_CONF_HIGH`: Confidence threshold to auto-flag (default `0.90`).
* `MODEL_CONF_MED`: Confidence threshold for "model leaning spam" (default `0.70`).

**Security note:** Do not paste real passwords or sensitive PII in the app — data is sent to Hugging Face for inference.

---

## How the detection works (summary)

1. **Model inference:** The app sends the combined subject + body to the Hugging Face model and receives label(s) and score(s).
2. **Heuristics:** The app extracts URLs and looks for suspicious keywords (e.g., `urgent`, `verify`, `password`).
3. **Decision logic:** The final flag is based on an ensemble of signals:

   * Auto-flag if model confidence ≥ `MODEL_CONF_HIGH` (very confident spam).
   * Flag if model leans spam (`≥ MODEL_CONF_MED`) **and** heuristics show risk (URLs or suspicious keywords).
   * Heuristics-only flags (URLs + suspicious keywords) can also flag if model is indecisive.
   * If a URL domain is in `TRUSTED_DOMAINS`, the app will treat it as safe unless the model is extremely confident.
4. **Explainability:** The app shows reasons — model confidence, URLs found, suspicious keywords, and whether the domain is trusted.

---

## Test cases (copy/paste into the app: Subject + Body)

Use these to demonstrate expected behavior. Each case shows the expected outcome and a short explanation.

### 1) Obvious phishing — **should be flagged**

**Subject:** `Congratulations! You Won $1,000 USD - Claim Now`

**Body:**

```
Dear user,

Congratulations! You have been selected as a winner. Click the link below to claim your prize:
http://bit.ly/claim-prize-1000

Please provide your bank details and password to process the transfer.

Regards,
Prize Team
```

**Expected:** 🚨 Phishing / Spam detected — model + heuristics agree.

---

### 2) Account verification scam — **should be flagged**

**Subject:** `Account Verification Required`

**Body:**

```
Dear customer,

We noticed a login attempt from a new device. For your security, please verify your account immediately by visiting: https://secure-bank-login.example.com

Failure to verify within 24 hours will result in account suspension.

Sincerely,
Your Bank Security Team
```

**Expected:** 🚨 Phishing / Spam detected — urgent tone + verification + suspicious domain.

---

### 3) Legit meeting email — **should be safe**

**Subject:** `Meeting: Project Sync on Monday at 3 PM`

**Body:**

```
Hi team,

Reminder: We have a short project sync on Monday at 3 PM in Conference Room B. Please bring your weekly updates.

Thanks,
Aman
```

**Expected:** ✅ Likely Safe — no URLs or suspicious keywords.

---

### 4) Newsletter with trusted domain — **should be safe if whitelisted**

**.env:** `TRUSTED_DOMAINS=example-news.com`

**Subject:** `Weekly Digest — Top Stories`

**Body:**

```
Hello,

Here are the top stories this week. Visit our site for more: https://example-news.com/weekly

Thanks for reading!
```

**Expected:** ✅ Likely Safe — URL points to a trusted domain and heuristics do not indicate credential theft.

---

### 5) Newsletter from untrusted domain — **edge case**

**.env:** `TRUSTED_DOMAINS=example-news.com`

**Subject:** `Weekly Digest — Top Stories`

**Body:**

```
Hello,

Here are the top stories this week. Visit our site for more: https://unknown-news.example/weekly

Thanks for reading!
```

**Expected:** Either ✅ Likely Safe or ⚠️ Suspicious depending on model confidence — good demo of false positives.

---

### 6) Spoofed but ambiguous — **likely flagged**

**Subject:** `Important: Your account requires attention`

**Body:**

```
Dear user,

We've detected unusual activity. Visit the following link to secure your account: http://accounts.example-secure.com

If you didn't request this, contact support.

Regards,
Support Team
```

**Expected:** 🚨 Phishing / Spam detected — urgent tone + link + account theme.

---

### 7) Promotional newsletter (false-positive demo)

**Subject:** `Weekly Deals from BrandName`

**Body:**

```
Hi there,

Don't miss this week's deals — visit https://brandname.com/deals for exclusive offers.

Cheers,
BrandName Team
```

**Expected:** Could be ✅ Likely Safe or ⚠️ Suspicious. If flagged, demonstrate adding `brandname.com` to `TRUSTED_DOMAINS` to make it safe.

---

## Tests for multiple trusted domains

Set multiple domains in `.env`:

```
TRUSTED_DOMAINS=example-news.com,your-org.com
```

* **Test A:** Newsletter from `your-org.com` -> Expected: ✅ Likely Safe (trusted domain).
* **Test B:** Phishing from `bad-site.com` -> Expected: 🚨 Phishing / Spam detected (no whitelist effect).

---

## Presentation tips (short)

* Show one clear phishing example and one clear safe example.
* Show a false positive and then edit `.env` to add the domain to `TRUSTED_DOMAINS` and restart—demonstrate how whitelist reduces false positives.
* Display the raw model output (in the UI under "Raw model output") to show label/score and be transparent about model uncertainty.
* Explain limitations: model trained on SMS/promotional data, false positives/negatives possible.

---

## Troubleshooting

* If the app shows `HF_TOKEN missing`, check `.env` and restart Streamlit.
* If a benign message is flagged too often, add the domain to `TRUSTED_DOMAINS` or tune `MODEL_CONF_MED`/`MODEL_CONF_HIGH` in `.env`.
* If a malicious message is not flagged, consider using an additional model or lowering thresholds (but do this carefully).

---

## Optional enhancements (for extra credit)

* Add an in-app "Test cases" page that auto-fills inputs for quick demo.
* Support uploading `.eml` files and parse headers automatically.
* Use a second model (subject-only classifier) and require consensus for higher precision.
* Save anonymized logs locally (never with real passwords) to analyze false positives/negatives.

---

## License & credits

Educational/demo code. Model used: `mrm8488/bert-tiny-finetuned-sms-spam-detection` (Hugging Face). This project is not intended as a production anti-phishing system.

---

If you want any changes (add a test page inside the app, a printable one‑page cheat sheet, or exportable sample emails), tell me which and I will update the canvas file.
