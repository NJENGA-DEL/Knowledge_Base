import streamlit as st
import pandas as pd

df=pd.read_csv("Sugarcane_diseases.csv")

st.title("Sugarcane Disease Knowledge Base")
st.write("Search for a sugarcane disease by name or symptom")

query = st.text_input("Enter disease name or symptom:")

if query:
    # Search in all columns
    results = df[df.apply(lambda row: query.lower() in row.to_string().lower(), axis=1)]
    if not results.empty:
        st.dataframe(results)
    else:
        st.write("No results found.")




