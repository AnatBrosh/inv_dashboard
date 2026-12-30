import datetime as change_date
import pandas as pd
import streamlit as st
from copy import copy
from openpyxl import load_workbook
from constants import (
    FILE_PATH,
    SHEET_NAME,
    DATE_COLS,
    MANUFACTURER_COL,
    SERVICE_COL,
    STATUS_COL,
    UPDATE_DATE_COL,
)

#st.set_page_config(page_title="עדכון מלאי ציוד", layout="wide")
st.title("✏️ עריכה ועדכון קובץ ציוד טכנולוגי")

#FILE_PATH = r"C:\Highschool_Dashboard\inventar.xlsx"
#SHEET_NAME = "גיליון1"  # אפשר לשנות לשם הגיליון, למשל "ציוד"
#DATE_COLS = ("תאריך אספקה", "תפוגת אחריות אחריות", "תפוגת אחריות", "תאריך עדכון", "תאריך דיווח")

def load_editable_data(path: str, sheet) -> pd.DataFrame:

    if "df" not in st.session_state:
        df = pd.read_excel(FILE_PATH, sheet_name=SHEET_NAME, engine="openpyxl")
        df.columns = df.columns.astype(str).str.strip()
        df = df.dropna(how="all").reset_index(drop=True)

    #st.write("סוגי הנתונים בכל עמודה (dtypes):")
    #st.dataframe(df.dtypes.astype(str), use_container_width=True)

    # המרת כל עמודות ה-object למחרוזת אחידה
    for col in df.select_dtypes(include=["object", "datetime"]).columns:
        if col.strip() in DATE_COLS:
            df[col] = (
                pd.to_datetime(df[col], errors="coerce", dayfirst=True)
                .dt.strftime("%d/%m/%Y")
                .fillna("")
            )
        else:
            df[col] = df[col].fillna("").astype(str)

    return df

try:
    df_original = load_editable_data(FILE_PATH, SHEET_NAME)
except Exception as e:
    st.error(f"שגיאה בטעינת הקובץ: {e}")
    st.stop()



st.caption("ערכי תאים ישירות בטבלה ולאחר מכן לחצי על כפתור השמירה למטה.")

# הגדרת תיבות בחירה לעמודות מתאימות (רק אם הן קיימות בטבלה)
col_cfg = {}

if STATUS_COL in df_original.columns:
    col_cfg[STATUS_COL] = st.column_config.SelectboxColumn(
        label=STATUS_COL,
        options=["בשימוש", "לא בשימוש", "לגריעה"],
        required=True,
    )

if MANUFACTURER_COL in df_original.columns:
    # בניית רשימת ספקים קיימים מתוך הטבלה + הוספת אפשרות ריקה או חדשה
    existing_suppliers = sorted([s for s in df_original[MANUFACTURER_COL].unique() if s != ""])
    col_cfg[MANUFACTURER_COL] = st.column_config.SelectboxColumn(
        label=MANUFACTURER_COL,
        options=existing_suppliers + ["אחר"],
    )

if SERVICE_COL in df_original.columns:
    # בניית רשימת ספקים קיימים מתוך הטבלה + הוספת אפשרות ריקה או חדשה
    existing_suppliers = sorted([s for s in df_original[SERVICE_COL].unique() if s != ""])
    col_cfg[SERVICE_COL] = st.column_config.SelectboxColumn(
        label=SERVICE_COL,
        options=existing_suppliers,
    )

# טבלה ניתנת לעריכה
edited_df = st.data_editor(
    df_original,
    column_config=col_cfg,
    num_rows="dynamic",  # מאפשר גם להוסיף או למחוק שורות אם צריך
    use_container_width=True,
    key="equipment_editor",
    disabled=["שם מוסד", "סוג מוסד", "סמל מוסד", "תאריך עדכון"]
)

col1, col2 = st.columns(2)

with col1:
    save_clicked = st.button("💾 שמור שינויים לקובץ Excel", type="primary")

with col2:
    graphs_clicked = st.button("📊 מעבר לגרפים", key="btn_graphs")

if save_clicked:
    try:
        cols_to_check = [col for col in df_original.columns if col != UPDATE_DATE_COL]

        def normalize_for_compare(df_in: pd.DataFrame) -> pd.DataFrame:
            out = df_in[cols_to_check].copy()
            for col in out.columns:
                if col.strip() in DATE_COLS:
                    out[col] = (
                        pd.to_datetime(out[col], errors="coerce", dayfirst=True)
                        .dt.strftime("%Y-%m-%d")
                        .fillna("")
                    )
                else:
                    out[col] = (
                        out[col]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                        .replace({"nan": "", "None": "", "NaT": ""})
                    )
            return out            
        
        # השוואה בטוחה רק על השורות שהיו קיימות במקור
        common_idx = edited_df.index.intersection(df_original.index)
        orig_norm = normalize_for_compare(df_original.loc[common_idx])
        edit_norm = normalize_for_compare(edited_df.loc[common_idx])

        changed_idx = common_idx[(orig_norm != edit_norm).any(axis=1)]
        # שורות חדשות שנוספו
        new_idx = edited_df.index.difference(df_original.index)
        rows_to_stamp = changed_idx.union(new_idx)

        if len(rows_to_stamp) > 0:
            edited_df.loc[rows_to_stamp, "תאריך עדכון"] = change_date.date.today().strftime("%d/%m/%Y")

        # פתיחת הקובץ והגיליון הקיימים מבלי למחוק עיצוב
        wb = load_workbook(FILE_PATH)
        ws = wb[SHEET_NAME] if not isinstance(SHEET_NAME, int) else wb.worksheets[SHEET_NAME]

        # מיפוי שם עמודה -> מספר עמודה באקסל (לפי שורה 1)
        header_to_col = {}
        for col_idx in range(1, ws.max_column + 1):
            val = ws.cell(row=1, column=col_idx).value
            if val is not None:
                header_to_col[str(val).strip()] = col_idx

        # כתיבת הנתונים החדשים תוך שמירה על עיצוב התאים
        old_max_row = ws.max_row
        for row_offset, (_, row_data) in enumerate(edited_df.iterrows(), start=2):
            for col_name in edited_df.columns:
                if col_name not in header_to_col:
                    continue
                col_idx = header_to_col[col_name]
                cell = ws.cell(row=row_offset, column=col_idx)
                value = row_data[col_name]

                if pd.isna(value) or str(value).strip() == "":
                    cell.value = None
                elif col_name.strip() in ("מספר ירוק", "סמל מוסד"):
                    try:
                        clean_val = str(value).strip().replace(",", "")
                        num = float(clean_val)
                        cell.value = int(num) if num.is_integer() else num
                        cell.data_type = "n"          # כופה שמירה כמספר באקסל
                        cell.number_format = "0"      # פורמט נומרי שלם
                    except ValueError:
                        cell.value = value
                #elif col_name.strip() in ("תאריך אספקה", "תפוגת אחריות", "תאריך עדכון", "תאריך דיווח"):
                elif col_name.strip() in DATE_COLS:
                    dt = pd.to_datetime(value, errors="coerce", dayfirst=True)
                    if pd.notna(dt):
                        cell.value = dt.date()
                        cell.number_format = "dd/mm/yyyy"
                    else:
                        cell.value = value
                else:
                    cell.value = value

                # אם נוספה שורה חדשה, העתקת העיצוב מהשורה שמעליה
                if row_offset > old_max_row and row_offset > 2:
                    template_cell = ws.cell(row=row_offset - 1, column=col_idx)
                    if template_cell.has_style:
                        cell.font = copy(template_cell.font)
                        cell.border = copy(template_cell.border)
                        cell.fill = copy(template_cell.fill)
                        cell.number_format = template_cell.number_format
                        cell.alignment = copy(template_cell.alignment)

        # אם נמחקו שורות בטבלה, ניקוי התאים המיותרים שנשארו למטה
        new_max_row = len(edited_df) + 1
        if new_max_row < old_max_row:
            for r in range(new_max_row + 1, old_max_row + 1):
                for col_idx in header_to_col.values():
                    ws.cell(row=r, column=col_idx).value = None

        wb.save(FILE_PATH)
        st.success("השינויים נשמרו בהצלחה עם העיצוב המקורי!")
    except PermissionError:
        st.error("אין גישה לכתיבה לקובץ. ייתכן שהוא פתוח ב-Excel—סגרי אותו ונסי שוב.")
    except Exception as e:
        st.error(f"שגיאה בשמירת הקובץ: {e}")

if graphs_clicked:
    st.session_state["edited_df"] = edited_df.copy()
    st.switch_page("graphs.py")

    st.subheader("🚨 התראות ובקרה")

### התראות
# הגדרת התאריך של היום ללא שעה, להשוואה מדויקת
today = pd.Timestamp.today().normalize()
soon_threshold = today + pd.Timedelta(days=30)

# 1. בדיקת ציוד חסר ספק
if MANUFACTURER_COL in df.columns:
    supplier_series = df[MANUFACTURER_COL].fillna("").astype(str).str.strip()
    missing_supplier_df = df[supplier_series == ""]

    if not missing_supplier_df.empty:
        st.warning(f"⚠️ נמצאו **{len(missing_supplier_df)}** פריטים ללא ספק משויך.")
        with st.expander("הצג את הפריטים ללא ספק"):
            st.dataframe(missing_supplier_df, use_container_width=True)
    else:
        st.success("✅ לכל הפריטים במלאי משויך ספק.")