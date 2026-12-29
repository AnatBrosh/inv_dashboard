import datetime as change_date
import pandas as pd
import streamlit as st
import plotly.express as px
from constants import (
    SHEET_NAME,
    DATE_COLS,
    MANUFACTURER_COL,
    SERVICE_COL,
    STATUS_COL,
    UPDATE_DATE_COL,
    SCHOOL_COL,
    ITEM_COL,
)

st.title("📊 ניתוח הפעילות")

if st.button("⬅️ טען קבצים"):
    st.switch_page("uploadExcels.py")

if "combined_df" not in st.session_state:
    st.warning("לא נמצאה טבלה להצגה. חזרי לעמוד העריכה ולחצי על כפתור המעבר לגרפים.")
    st.stop()

df = st.session_state["combined_df"]


col1, col2, col3, col4 = st.columns(4)

with col1:

    if MANUFACTURER_COL in df.columns:
        # ניקוי ערכים ריקים וספירת כמות לכל ספק
        counts = (
            df[MANUFACTURER_COL]
            .astype(str)
            .str.strip()
            .replace("", None)
            .dropna()
            .value_counts()
            .reset_index()
        )
        counts.columns = ["ספק", "כמות"]

        figSup = px.pie(
            counts,
            names="ספק",
            values="כמות",
            title="התפלגות ספקי ציוד",
            hole=0.0,  # שנה ל-0.4 אם תרצי גרף דונאט
        )

        figSup.update_layout(
            title=dict(
                text="התפלגות ספקי ציוד",
                x=1,
                xanchor="right",
            ),
            hoverlabel=dict(align="right"),
            legend=dict(
                title=dict(text="ספק ציוד"),
                x=1.02,
                y=1,
                xanchor="left",
                yanchor="top",
            ),
        )
        figSup.update_traces(textposition="inside", textinfo="percent+label")

        st.plotly_chart(figSup, use_container_width=True)

        # טבלת סיכום קטנה עם אחוזים מדויקים
        counts["אחוז"] = (counts["כמות"] / counts["כמות"].sum() * 100).round(1).astype(str) + "%"
        st.dataframe(counts, use_container_width=True, hide_index=True)
    else:
        st.error(f"העמודה '{MANUFACTURER_COL}' לא נמצאה. העמודות הקיימות הן: {list(df.columns)}")
        
with col2:

    if SERVICE_COL in df.columns:
        # ניקוי ערכים ריקים וספירת כמות לכל ספק שירות
        counts = (
            df[SERVICE_COL]
            .astype(str)
            .str.strip()
            .replace("", None)
            .dropna()
            .value_counts()
            .reset_index()
        )
        counts.columns = ["ספק שירות", "כמות"]

        figSrv = px.pie(
            counts,
            names="ספק שירות",
            values="כמות",
            title="התפלגות ספקי שירות",
            hole=0.0,  # שנה ל-0.4 אם תרצי גרף דונאט
        )
        figSrv.update_layout(
            title=dict(
                text="התפלגות ספקי שירות",
                x=1,
                xanchor="right",
            ),
            hoverlabel=dict(align="right"),
            legend=dict(
                title=dict(text="ספק שירות"),
                x=1.02,
                y=1,
                xanchor="left",
                yanchor="top",
            ),
        )
        figSrv.update_traces(textposition="inside", textinfo="percent+label")

        st.plotly_chart(figSrv, use_container_width=True)

        # טבלת סיכום קטנה עם אחוזים מדויקים
        counts["אחוז"] = (counts["כמות"] / counts["כמות"].sum() * 100).round(1).astype(str) + "%"
        st.dataframe(counts, use_container_width=True, hide_index=True)
    else:
        st.error(f"העמודה '{SERVICE_COL}' לא נמצאה. העמודות הקיימות הן: {list(df.columns)}")

with col3:
    if SCHOOL_COL in df.columns and ITEM_COL in df.columns:
        # סינון לשורות שבהן שם הפריט הוא "מחשב נייד"
        laptops_df = df[df[ITEM_COL].astype(str).str.strip() == "מחשב נייד"]
        if laptops_df.empty:
            st.info("לא נמצאו רשומות עם שם פריט 'מחשב נייד'.")
        else:
            school_counts = (
                laptops_df[SCHOOL_COL]
                .astype(str)
                .str.strip()
                .replace("", None)
                .dropna()
                .value_counts()
                .reset_index()
            )
            school_counts.columns = ["בית ספר", "כמות"]

            fig_laptops = px.bar(
                school_counts,
                x="בית ספר",
                y="כמות",
                text="כמות",
                title="התפלגות מחשבים ניידים לפי בית ספר",
            )

            fig_laptops.update_traces(textposition="outside")
            fig_laptops.update_layout(
                title=dict(
                    text="מספר מחשבים ניידים לפי בית ספר",
                    x=1,
                    xanchor="right",
                ),
                xaxis_title="מוסד",
                yaxis_title="כמות מחשבים ניידים",
                hoverlabel=dict(align="right"),
            )

            st.plotly_chart(fig_laptops, use_container_width=True)
    else:
        st.error(f"העמודה '{SCHOOL_COL}' לא נמצאה. העמודות הקיימות הן: {list(df.columns)}")

with col4:
    if SCHOOL_COL in df.columns and ITEM_COL in df.columns:
        # סינון לשורות שבהן שם הפריט הוא "מחשב נייח"
        stations_df = df[df[ITEM_COL].astype(str).str.strip() == "מחשב נייח"]
        if stations_df.empty:
            st.info("לא נמצאו רשומות עם שם פריט 'מחשב נייח'.")
        else:
            school_counts = (
                stations_df[SCHOOL_COL]
                .astype(str)
                .str.strip()
                .replace("", None)
                .dropna()
                .value_counts()
                .reset_index()
            )
            school_counts.columns = ["בית ספר", "כמות"]

            fig_stations = px.bar(
                school_counts,
                x="בית ספר",
                y="כמות",
                text="כמות",
                title="התפלגות מחשבים נייחים לפי בית ספר",
            )

            fig_stations.update_traces(textposition="outside")
            fig_stations.update_layout(
                title=dict(
                    text="מספר מחשבים נייחים לפי בית ספר",
                    x=1,
                    xanchor="right",
                ),
                xaxis_title="מוסד",
                yaxis_title="כמות מחשבים נייחים",
                hoverlabel=dict(align="right"),
            )

            st.plotly_chart(fig_stations, use_container_width=True)
    else:
        st.error(f"העמודה '{SCHOOL_COL}' לא נמצאה. העמודות הקיימות הן: {list(df.columns)}")