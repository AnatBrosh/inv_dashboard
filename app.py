import streamlit as st

st.set_page_config(page_title="עדכון מלאי ציוד", layout="wide")

pg = st.navigation(
    [
        #st.Page("editor.py", title="עריכת מלאי", icon="✏️"),
        st.Page("uploadExcels.py", title="העלאת קבצים", icon="📤"),
        st.Page("graphs.py", title="ניתוח הפעילות", icon="📊"),
    ],
    #position="hidden",  # מסתיר את תפריט הצד האוטומטי אם רוצים ניווט רק בכפתורים
)

pg.run()
