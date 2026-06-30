import json

import streamlit as st
import requests

st.title("DSGVO Purpose-Based Document Access Agent")

with st.form("purpose_form"):
    document_name = st.text_input("Document Name (e.g., 'Employee Salary Report')")
    purpose = st.text_area("Purpose for requesting this document")
    submitted = st.form_submit_button("Check Legality")

if submitted:
    response = requests.post("http://localhost:8000/request/process", json={
        "document_name": document_name,
        "purpose": purpose
    })
    if response.status_code == 200:
        st.success("Request processed")
        # st.json(response.json())
        # Grab the data, parse the 'decision' string into a real JSON object, then display it
        data = response.json()
        data["decision"] = json.loads(data["decision"])
        st.json(data)
    else:
        st.error("Error processing request")