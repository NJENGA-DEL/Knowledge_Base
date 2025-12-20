import streamlit as st
import pandas as pd
import os

# -----------------------------
# File paths
# -----------------------------
KB_FILE = "Sugarcane_diseases.csv"
PENDING_FILE = "pending.csv"
PROLOG_FILE = "sugarcane_facts.pl"

# -----------------------------
# Load CSV files safely
# -----------------------------
try:
    df = pd.read_csv(KB_FILE)
except (FileNotFoundError, pd.errors.EmptyDataError):
    df = pd.DataFrame(columns=["Disease","Symptoms","Cause","Management"])

try:
    pending = pd.read_csv(PENDING_FILE)
except (FileNotFoundError, pd.errors.EmptyDataError):
    pending = pd.DataFrame(columns=["Disease","Symptoms","Cause","Management"])

# -----------------------------
# Streamlit App
# -----------------------------
st.title("Sugarcane Disease Knowledge Base")

menu_options = ["Search Disease", "Submit New Disease", "Admin Review"]
menu = st.radio("Select mode:", menu_options)

# -----------------------------
# 1️⃣ Search Disease
# -----------------------------
if menu == "Search Disease":
    st.write("Search for a disease by name or symptom")
    query = st.text_input("Enter disease name or symptom:")

    if query:
        results = df[df.apply(lambda row: query.lower() in row.to_string().lower(), axis=1)]
        if not results.empty:
            st.subheader("Search Results")
            st.dataframe(results)
        else:
            st.warning("No results found for your query.")

# -----------------------------
# 2️⃣ Submit New Disease
# -----------------------------
elif menu == "Submit New Disease":
    st.subheader("Add New Disease (Pending Expert Review)")
    
    with st.form("add_disease_form"):
        new_disease = st.text_input("Disease Name")
        new_symptoms = st.text_area("Symptoms (comma or semicolon separated)")
        new_cause = st.text_input("Cause / Pathogen")
        new_management = st.text_area("Management / Control Measures")
        submitted = st.form_submit_button("Submit for Review")
        
        if submitted:
            # Validation
            errors = []
            if new_disease.strip() == "":
                errors.append("Disease name cannot be empty.")
            if new_symptoms.strip() == "":
                errors.append("Symptoms cannot be empty.")
            if new_cause.strip() == "":
                errors.append("Cause cannot be empty.")
            if new_management.strip() == "":
                errors.append("Management information cannot be empty.")
            if new_disease.lower() in df['Disease'].str.lower().values:
                errors.append("This disease already exists in the knowledge base.")
            
            if errors:
                for e in errors:
                    st.error(e)
            else:
                # Save to pending
                pending = pd.concat([pending, pd.DataFrame([{
                    "Disease": new_disease.strip(),
                    "Symptoms": new_symptoms.strip(),
                    "Cause": new_cause.strip(),
                    "Management": new_management.strip()
                }])])
                pending.to_csv(PENDING_FILE, index=False)
                st.success("Submitted for expert review. It will be added to the knowledge base after approval.")

# -----------------------------
# 3️⃣ Admin Review (Password Protected)
# -----------------------------
elif menu == "Admin Review":
    # Password protection
    ADMIN_PASSWORD = "i cant believe"  # <-- set your desired password here
    password = st.text_input("Enter Admin password:", type="password")

    if password:  # only check after user types
        if password != ADMIN_PASSWORD:
            st.warning("Incorrect password. Access denied.")
            st.stop()
    else:
        st.info("Please enter the admin password to access this section.")
        st.stop()

    # Admin interface
    st.subheader("Review Pending Submissions")
    
    if not pending.empty:
        approved_indices = []
        for i, row in pending.iterrows():
            if st.checkbox(f"{row['Disease']} ({row['Symptoms']})", key=i):
                approved_indices.append(i)
        
        if st.button("Approve Selected"):
            if approved_indices:
                approved_rows = pending.loc[approved_indices]
                
                # Append to main CSV
                df = pd.concat([df, approved_rows], ignore_index=True)
                df.to_csv(KB_FILE, index=False)
                
                # Remove from pending
                pending = pending.drop(approved_indices)
                pending.to_csv(PENDING_FILE, index=False)
                
                # Generate Prolog facts
                with open(PROLOG_FILE, "w") as f:
                    for idx, row in df.iterrows():
                        disease = row['Disease']
                        symptoms = [s.strip() for s in row['Symptoms'].replace(',', ';').split(';')]
                        cause = row['Cause']
                        management = row['Management']
                        
                        f.write(f'disease("{disease}").\n')
                        for s in symptoms:
                            f.write(f'symptom("{disease}", "{s}").\n')
                        f.write(f'cause("{disease}", "{cause}").\n')
                        f.write(f'management("{disease}", "{management}").\n')
                
                st.success(f"{len(approved_rows)} entries approved and Prolog facts updated.")
            else:
                st.warning("No entries selected for approval.")
    else:
        st.info("No pending submissions to review.")
