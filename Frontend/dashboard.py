import streamlit as st
import requests
import json

# --- Page Configuration ---
st.set_page_config(
    page_title="DSGVO Purpose Agent",
    page_icon="⚖️",
    layout="centered"
)

# --- Custom CSS for better styling ---
st.markdown("""
<style>
    .main-header {
        text-align: center;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 2rem;
    }
    .card {
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border: 1px solid #e0e0e0;
        background-color: #f9f9f9;
    }
    .success-card {
        border-left: 6px solid #28a745;
        background-color: #eaffea;
    }
    .error-card {
        border-left: 6px solid #dc3545;
        background-color: #ffeaea;
    }
    .neutral-card {
        border-left: 6px solid #007bff;
        background-color: #eaf3ff;
    }
    .legal-basis {
        font-size: 1.2rem;
        font-weight: bold;
        color: #0056b3;
    }
    .confidence-high { color: #28a745; font-weight: bold; }
    .confidence-med { color: #ffc107; font-weight: bold; }
    .confidence-low { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- Main Title ---
st.markdown('<div class="main-header">⚖️ DSGVO Purpose-Based Document Access Agent</div>', unsafe_allow_html=True)

# --- Input Form ---
with st.form("purpose_form"):
    st.markdown("### 📄 Enter Request Details")
    document_name = st.text_input("Document Name (e.g., 'Employee Salary Report')", placeholder="e.g. Customer Contact List")
    purpose = st.text_area("Purpose for requesting this document", placeholder="e.g. Send promotional emails to our customers")
    submitted = st.form_submit_button("🚀 Check Legality", type="primary")

# --- Processing ---
if submitted:
    if not document_name or not purpose:
        st.error("❌ Both Document Name and Purpose are required.")
    else:
        with st.spinner("🤖 Agents are analyzing the purpose under DSGVO..."):
            try:
                response = requests.post("http://localhost:8000/request/process", json={
                    "document_name": document_name,
                    "purpose": purpose
                })

                if response.status_code == 200:
                    data = response.json()
                    
                    # 🛠️ Fix: Parse the 'decision' string into a real JSON object
                    if "decision" in data and isinstance(data["decision"], str):
                        try:
                            data["decision"] = json.loads(data["decision"])
                        except:
                            pass

                    st.success("✅ Request processed successfully")
                    
                    # --- Display Decision Card ---
                    decision_data = data.get("decision", {})
                    decision = decision_data.get("decision", "Unknown")
                    legal_basis = decision_data.get("legal_basis", "N/A")
                    explanation = decision_data.get("explanation", "No explanation provided.")
                    confidence = decision_data.get("confidence_score", 0)

                    # Determine Card Color (Explicit Logic)
                    if decision == "Allowed":
                        card_class = "success-card"
                        status_icon = "✅"
                    elif decision == "Denied":
                        card_class = "error-card"
                        status_icon = "🚫"
                    elif decision == "Undetermined":
                        card_class = "neutral-card"
                        status_icon = "⚖️"
                    else:
                        card_class = "neutral-card"
                        status_icon = "⚖️"

                    st.markdown(f"""
                    <div class="card {card_class}">
                        <h3>{status_icon} Decision: <strong>{decision}</strong></h3>
                        <hr>
                        <div class="legal-basis">📜 Legal Basis: {legal_basis}</div>
                        <p style="margin-top: 15px;"><strong>Explanation:</strong><br>{explanation}</p>
                        <p style="margin-top: 10px;">
                            <strong>Confidence Score: </strong>
                            <span class="{'confidence-high' if confidence >= 80 else 'confidence-med' if confidence >= 50 else 'confidence-low'}">
                                {confidence}%
                            </span>
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    # --- Display Evidence ---
                    evidence = data.get("evidence", [])
                    if evidence:
                        with st.expander("📚 View Evidence (DSGVO Clauses Used)"):
                            for i, clause in enumerate(evidence):
                                st.markdown(f"**Clause {i+1}:**")
                                # If clause is a dict (from new backend), extract text
                                if isinstance(clause, dict):
                                    st.text_area(f"clause_{i+1}", clause.get("text", ""), height=100, disabled=True)
                                else:
                                    st.text_area(f"clause_{i+1}", clause, height=100, disabled=True)
                    else:
                        st.info("📝 No specific evidence clauses were retrieved for this simple decision.")

                else:
                    st.error(f"❌ API Error: {response.status_code} - {response.text}")

            except requests.exceptions.ConnectionError:
                st.error("❌ Could not connect to the backend. Make sure `uvicorn main:app --reload` is running in a separate terminal.")
            except Exception as e:
                st.error(f"❌ An unexpected error occurred: {str(e)}")