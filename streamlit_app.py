import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Luxury Skincare Dashboard", layout="wide")
DATA_FILE = "ibr final responses for dashboard 2.xlsx"

st.title("Luxury Skincare Dashboard — Presentation Ready (No Clustering)")

@st.cache_data
def load_sheets(path):
    xls = pd.ExcelFile(path, engine="openpyxl")
    return {s: pd.read_excel(path, sheet_name=s, engine="openpyxl") for s in xls.sheet_names}

try:
    sheets = load_sheets(DATA_FILE)
except Exception as e:
    st.error(f"Could not load Excel file: {e}")
    st.stop()

mode = st.sidebar.selectbox("Mode", ["Single brand", "Compare brands"])

if mode == "Single brand":
    brand = st.sidebar.selectbox("Brand", list(sheets.keys()))
    df = sheets[brand]
    st.subheader(f"Overview — {brand}")
    st.write(df.head())

    # Basic KPIs
    st.metric("Rows", df.shape[0])
    if "purchase intention" in df.columns:
        st.metric("Purchase intention mean", round(pd.to_numeric(df["purchase intention"], errors="coerce").mean(),3))

    # Example visuals
    if "age group" in df.columns:
        st.plotly_chart(px.histogram(df, x="age group", title="Age group distribution"))
    if "live in uae" in df.columns:
        st.plotly_chart(px.pie(df, names="live in uae", title="Live in UAE"))
    if "time of using luxury skincare" in df.columns:
        st.plotly_chart(px.bar(df["time of using luxury skincare"].value_counts(), title="Time using skincare"))

    nums = df.select_dtypes(include="number")
    if nums.shape[1] >= 2:
        st.plotly_chart(px.imshow(nums.corr(), text_auto=True, title="Correlation heatmap"))

else:
    brands = list(sheets.keys())
    if len(brands) >= 2:
        a, b = st.selectbox("Brand A", brands), st.selectbox("Brand B", brands, index=1)
        df_a, df_b = sheets[a], sheets[b]
        st.subheader(f"Comparing {a} vs {b}")
        st.metric(f"{a} rows", df_a.shape[0])
        st.metric(f"{b} rows", df_b.shape[0])
        if "purchase intention" in df_a.columns and "purchase intention" in df_b.columns:
            st.metric("Δ Purchase intention", round(df_a["purchase intention"].mean() - df_b["purchase intention"].mean(),3))
        nums_a = df_a.select_dtypes(include="number")
        nums_b = df_b.select_dtypes(include="number")
        if nums_a.shape[1] >= 2:
            st.plotly_chart(px.imshow(nums_a.corr(), text_auto=True, title=f"{a} correlations"))
        if nums_b.shape[1] >= 2:
            st.plotly_chart(px.imshow(nums_b.corr(), text_auto=True, title=f"{b} correlations"))
