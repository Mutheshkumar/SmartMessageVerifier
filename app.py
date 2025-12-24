import streamlit as st
import re
import requests

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="Fake Internship Detector",
    layout="centered"
)

st.title("🛡️ Internship Authenticity Checker")
st.caption("AI-inspired verification system for students (Educational Purpose Only)")

# ---------------- HELPERS ----------------
FREE_EMAIL_DOMAINS = [
    "gmail.com", "yahoo.com", "outlook.com", "hotmail.com"
]

SCAM_KEYWORDS = [
    "fee", "payment", "registration", "onboarding",
    "pay", "charges", "deposit",
    "urgent", "limited seats", "today", "no interview",
    "direct selection", "whatsapp", "certificate guaranteed"
]

def extract_emails(text):
    return re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)

def extract_urls(text):
    return re.findall(r"https?://[^\s]+", text)

def check_website(url):
    try:
        response = requests.get(url, timeout=5)
        return response.status_code == 200
    except:
        return False

def analyze_message(message, company_email, company_website):
    risk = 0
    reasons = []

    text = message.lower()

    # 1️⃣ Payment check
    if any(word in text for word in ["fee", "payment", "pay", "charges", "deposit"]):
        risk += 40
        reasons.append("Asking for money / fees")

    # 2️⃣ Scam language check
    for keyword in SCAM_KEYWORDS:
        if keyword in text:
            risk += 5
    if risk >= 55:
        reasons.append("Scam-like language detected")

    # 3️⃣ Email domain check
    emails = extract_emails(message)
    emails += extract_emails(company_email)

    for email in emails:
        domain = email.split("@")[-1]
        if domain in FREE_EMAIL_DOMAINS:
            risk += 20
            reasons.append(f"Free email domain used ({domain})")
            break

    # 4️⃣ Website verification
    websites = extract_urls(message)
    if company_website:
        websites.append(company_website)

    if websites:
        valid_site = False
        for site in websites:
            if check_website(site):
                valid_site = True
                break
        if not valid_site:
            risk += 20
            reasons.append("Company website not reachable")
    else:
        risk += 15
        reasons.append("No official company website provided")

    # 5️⃣ Final decision
    if risk >= 61:
        verdict = "❌ Likely FAKE"
        color = "red"
    elif risk >= 31:
        verdict = "⚠️ Suspicious"
        color = "orange"
    else:
        verdict = "✅ Likely GENUINE"
        color = "green"

    return verdict, risk, reasons, color

# ---------------- UI ----------------
message = st.text_area(
    "📩 Paste Internship / Job Message",
    height=220,
    placeholder="Paste the internship email or message here..."
)

company_email = st.text_input(
    "🏢 Company Email (optional)",
    placeholder="example@company.com"
)

company_website = st.text_input(
    "🌐 Company Website (optional)",
    placeholder="https://company.com"
)

if st.button("🔍 Check Authenticity"):
    if not message.strip():
        st.warning("Please paste a message to analyze.")
    else:
        verdict, risk, reasons, color = analyze_message(
            message, company_email, company_website
        )

        st.markdown("---")
        st.subheader("🧾 Result")

        if color == "red":
            st.error(f"{verdict}  \nRisk Score: {risk}%")
        elif color == "orange":
            st.warning(f"{verdict}  \nRisk Score: {risk}%")
        else:
            st.success(f"{verdict}  \nRisk Score: {risk}%")

        if reasons:
            st.subheader("🔍 Reasons Detected")
            for r in set(reasons):
                st.write(f"• {r}")

        st.subheader("🛡️ Safety Advice")
        st.write(
            "- Never pay money for internships\n"
            "- Verify company domain email\n"
            "- Check LinkedIn company page\n"
            "- Contact official HR via website"
        )

st.markdown("---")
st.caption("⚠️ Disclaimer: This system provides AI-assisted risk analysis and is not legal verification.")
