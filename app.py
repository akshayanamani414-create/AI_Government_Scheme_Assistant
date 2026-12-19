import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from database.db import init_db, save_search, get_recent_searches
from models.recommendation import recommend_schemes, profile_from_answers
from utils.ai_assistant import get_ai_explanation

load_dotenv()
st.set_page_config(page_title="AI Government Scheme Assistant", page_icon="🏛️", layout="wide")
init_db()

st.title("🏛️ AI Government Scheme Assistant")
st.caption("Discover government schemes that may match your profile. Verify eligibility and deadlines on official government websites.")

with st.sidebar:
    st.header("About this project")
    st.write("A student project demonstrating scheme discovery, profile-based matching, and optional Gemini explanations.")
    st.info("This tool provides guidance only. Final eligibility is decided by the relevant government department.")

st.subheader("Tell us about the applicant")
with st.form("profile_form"):
    c1, c2 = st.columns(2)
    with c1:
        age = st.number_input("Age", min_value=0, max_value=120, value=21)
        state = st.selectbox("State / Union Territory", [
            "Telangana", "Andhra Pradesh", "Karnataka", "Maharashtra", "Tamil Nadu",
            "Delhi", "Uttar Pradesh", "Other"
        ])
        category = st.selectbox("Social category (optional)", [
            "Prefer not to say", "General", "OBC", "SC", "ST", "Minority"
        ])
    with c2:
        annual_income = st.number_input("Annual family income (₹)", min_value=0, value=200000, step=10000)
        occupation = st.selectbox("Occupation", [
            "Student", "Farmer", "Entrepreneur", "Unemployed", "Salaried",
            "Self-employed", "Women", "Other"
        ])
        gender = st.selectbox("Gender (optional)", ["Prefer not to say", "Female", "Male", "Other"])
    disability = st.checkbox("Applicant has a disability")
    rural = st.checkbox("Lives in a rural area")
    submitted = st.form_submit_button("Find matching schemes", type="primary")

if submitted:
    profile = profile_from_answers(age, state, annual_income, occupation, category, gender, disability, rural)
    results = recommend_schemes(profile)
    save_search(profile, len(results))
    st.session_state["profile"] = profile
    st.session_state["results"] = results

if "results" in st.session_state:
    results = st.session_state["results"]
    st.subheader(f"Potential matches ({len(results)})")
    if not results:
        st.warning("No close matches found in the sample dataset. Try adjusting the profile or adding more schemes to data/government_schemes.csv.")
    for item in results:
        scheme = item["scheme"]
        with st.container(border=True):
            st.markdown(f"### {scheme['scheme_name']}")
            st.write(scheme["description"])
            st.write(f"**Department:** {scheme['department']}  ·  **Benefit:** {scheme['benefit']}")
            st.write(f"**Match score:** {item['score']}%")
            st.write(f"**Why it may match:** {', '.join(item['reasons']) if item['reasons'] else 'General scheme; check official criteria.'}")
            if scheme.get("official_url"):
                st.link_button("Open official information", scheme["official_url"])
            if st.button("Explain this scheme with AI", key=f"ai_{scheme['scheme_id']}"):
                explanation = get_ai_explanation(scheme, st.session_state.get("profile", {}))
                st.info(explanation)

st.divider()
st.subheader("Recent searches on this device")
history = get_recent_searches()
if history:
    st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)
else:
    st.caption("No searches saved yet.")
