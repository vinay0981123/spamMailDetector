# app.py
import streamlit as st
from analyzer import analyze_text
from config import HF_TOKEN, TRUSTED_DOMAINS

st.set_page_config(page_title="AI Phishing Email Detector", page_icon="🛡️", layout="centered")
st.title("🛡️ AI-Powered Phishing Email Detector (Refactored)")
st.markdown(
    "Paste email fields below. The app uses a Hugging Face model + heuristics. "
    "Trusted domains are loaded from `.env`."
)

if not HF_TOKEN:
    st.warning("HF_TOKEN missing — please add HF_TOKEN to your .env file and restart the app.")

st.markdown("**Trusted domains (whitelist)** (loaded from `.env`):")
if TRUSTED_DOMAINS:
    st.write(", ".join(sorted(TRUSTED_DOMAINS)))
else:
    st.info("No trusted domains set. Add TRUSTED_DOMAINS in your `.env` (comma-separated) to reduce false positives.")

with st.form("email_form"):
    from_addr = st.text_input("From (optional)", placeholder="sender@example.com")
    subject = st.text_input("Subject", placeholder="Enter email subject")
    body = st.text_area("Body", height=260, placeholder="Paste email body or full message here")
    submitted = st.form_submit_button("Analyze")

if submitted:
    if not subject.strip() and not body.strip():
        st.warning("Please provide a subject and/or body to analyze.")
    else:
        with st.spinner("Analyzing..."):
            result = analyze_text(subject, body)

        if "error" in result:
            st.error("Error analyzing text:")
            st.write(result.get("error"))
            if "raw" in result:
                with st.expander("Raw response"):
                    st.write(result["raw"])
        else:
            # Present result
            if result["flagged"]:
                st.markdown(f"### 🚨 {result['label']}")
                st.metric(label="Model confidence", value=f"{result['confidence']:.1%}")
                st.error("This message is flagged as suspicious. Follow the recommendations below.")
            else:
                st.markdown(f"### ✅ {result['label']}")
                st.metric(label="Model confidence", value=f"{result['confidence']:.1%}")
                st.success("This message appears likely safe (combined checks).")

            st.markdown("#### Why (decision reasons)")
            for r in result.get("reasons", []):
                st.write("- " + r)

            st.markdown("#### Heuristic details")
            if result["urls"]:
                st.write(f"- 🔗 URLs found: {len(result['urls'])}")
                for u in result["urls"]:
                    st.write(f"  - `{u}`")
            else:
                st.write("- 🔗 No URLs detected.")

            if result["heuristics"]["suspicious_keywords"]:
                st.write(f"- ⚠️ Suspicious keywords: {', '.join(result['heuristics']['suspicious_keywords'])}")
            else:
                st.write("- ✅ No suspicious keywords found.")

            st.markdown("#### Next steps / tips")
            st.write(
                "- If suspicious: do NOT click links or open attachments.\n"
                "- Verify sender by contacting the organization on known channels.\n"
                "- For demos: add trusted domains to `.env` to reduce false positives.\n"
                "- This is a demo — do not paste real passwords or extremely sensitive content."
            )

            with st.expander("Raw model output (debug)"):
                st.write(result["raw"])
