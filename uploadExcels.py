import streamlit as st
import pandas as pd
import plotly.express as px
from constants import DATE_COLS


st.title("טעינת קבצים")

# לחצן להעלאת קבצים (אפשר להעלות כמה קבצים יחד)
uploaded_files = st.file_uploader(
    "בחר קובצי אקסל להוספה",
    type=["xlsx", "xls"],
    accept_multiple_files=True  # אם תרצה רק קובץ אחד בכל פעם, שנה ל-False
)

if uploaded_files:
    dfs = []
    for file in uploaded_files:
        df = pd.read_excel(file, engine="openpyxl")
        dfs.append(df)
    
    # איחוד כל הקבצים לטבלה אחת (בהנחה שהמבנה שלהם דומה)
    combined_df = pd.concat(dfs, ignore_index=True)
    #st.write("מספר שורות: ", len(combined_df))


    # המרת כל עמודות ה-object למחרוזת אחידה
    for col in combined_df.select_dtypes(include=["object", "datetime"]).columns:
        if col.strip() in DATE_COLS:
            combined_df[col] = pd.to_datetime(combined_df[col], errors="coerce", dayfirst=True).dt.strftime("%d/%m/%Y").fillna("")
        else:
            combined_df[col] = combined_df[col].fillna("").astype(str)
    
    st.success(f"נטענו {len(uploaded_files)} קבצים בהצלחה!")
    st.session_state["combined_df"] = combined_df.copy()
    st.write("הועלו ", len(combined_df), " שורות")
    st.dataframe(combined_df)