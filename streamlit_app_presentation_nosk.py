
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Luxury Skincare — Presentation Dashboard", layout="wide")

DATA_FILE = "ibr final responses for dashboard 2.xlsx"
NUMERIC_CANDIDATES = ["transparency","consistency","would recommend","sustainable","personalized",
                      "authentic brand","Halal certification","pricing"," Gen Z consumers",
                      "brand loyalty","purchase intention"]

# ---------- Helpers ----------
@st.cache_data(show_spinner=False)
def list_sheets(path: str):
    xls = pd.ExcelFile(path, engine="openpyxl")
    return [s.strip() for s in xls.sheet_names]

@st.cache_data(show_spinner=False)
def load_sheet(path: str, sheet: str):
    df = pd.read_excel(path, sheet_name=sheet, engine="openpyxl")
    df.columns = [c.strip() for c in df.columns]
    for c in NUMERIC_CANDIDATES:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df

def numeric_cols(df: pd.DataFrame):
    return df.select_dtypes(include=["number"]).columns.tolist()

def corr_heatmap(df):
    nums = numeric_cols(df)
    if len(nums) < 2:
        return None
    corr = df[nums].corr()
    fig = px.imshow(corr, text_auto=True, title="Correlation heatmap")
    fig.update_layout(height=500, margin=dict(l=10,r=10,t=40,b=10))
    return fig

def stacked_bar(df, x, stack, title):
    cros = pd.crosstab(df[x], df[stack])
    cros = cros.reindex(sorted(cros.index), axis=0)
    fig = go.Figure()
    for col in cros.columns:
        fig.add_bar(x=cros.index.astype(str), y=cros[col], name=str(col))
    fig.update_layout(barmode="stack", title=title, height=350, margin=dict(l=10,r=10,t=40,b=10))
    return fig

def heat_crosstab(df, row, col, title):
    tab = pd.crosstab(df[row], df[col])
    z = tab.values
    fig = go.Figure(data=go.Heatmap(z=z, x=tab.columns.astype(str), y=tab.index.astype(str), colorscale="Blues"))
    fig.update_layout(title=title, height=350, margin=dict(l=10,r=10,t=40,b=10))
    return fig

def radar_means(means: pd.Series, title):
    cats = means.index.tolist()
    vals = means.values.tolist()
    if len(cats) < 3:
        return None
    cats += [cats[0]]
    vals += [vals[0]]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=vals, theta=cats, fill='toself', name='Means'))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,5])), showlegend=False, title=title,
                      height=450, margin=dict(l=10,r=10,t=40,b=10))
    return fig

def pca_numpy(df, n_components=2):
    nums = numeric_cols(df)
    if len(nums) < n_components or df.shape[0] < 2:
        return None
    X = df[nums].dropna(axis=0, how="any")
    if X.shape[0] < 2:
        return None
    # standardize
    Xs = (X - X.mean()) / X.std(ddof=0)
    Xs = Xs.fillna(0.0).to_numpy()
    # PCA via SVD
    U, S, Vt = np.linalg.svd(Xs, full_matrices=False)
    coords = U[:, :n_components] * S[:n_components]
    pca_df = pd.DataFrame(coords, columns=[f"PC{i+1}" for i in range(n_components)], index=X.index)
    return pca_df

# ---------- UI ----------
st.title("Luxury Skincare — Presentation Dashboard (No scikit‑learn)")
st.caption("Multi‑brand analysis with 15+ visuals. Optimized for Streamlit Cloud on Python 3.13.")

try:
    sheet_names = list_sheets(DATA_FILE)
except Exception as e:
    st.error(f"Cannot open Excel '{DATA_FILE}': {e}")
    st.stop()

mode = st.sidebar.selectbox("Mode", ["Single brand", "Compare brands"])

if mode == "Single brand":
    brand = st.sidebar.selectbox("Brand / sheet", sheet_names)
    df = load_sheet(DATA_FILE, brand)

    st.subheader(f"Overview — {brand}")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Sample size", df.shape[0])
    if "purchase intention" in df.columns:
        c2.metric("Purchase intention (mean)", round(df["purchase intention"].mean(),3))
    if "would recommend" in df.columns:
        c3.metric("Would recommend (mean)", round(df["would recommend"].mean(),3))
    if "brand loyalty" in df.columns:
        c4.metric("Brand loyalty (mean)", round(df["brand loyalty"].mean(),3))

    # Filters
    with st.expander("Filters"):
        sel_age = st.multiselect("Age group", sorted(df.get("age group", pd.Series(dtype=str)).dropna().unique().tolist()))
        sel_live = st.multiselect("Live in UAE", sorted(df.get("live in uae", pd.Series(dtype=str)).dropna().unique().tolist()))
        sel_time = st.multiselect("Time using luxury skincare", sorted(df.get("time of using luxury skincare", pd.Series(dtype=str)).dropna().unique().tolist()))
    fdf = df.copy()
    if sel_age:  fdf = fdf[fdf["age group"].isin(sel_age)]
    if sel_live: fdf = fdf[fdf["live in uae"].isin(sel_live)]
    if sel_time: fdf = fdf[fdf["time of using luxury skincare"].isin(sel_time)]

    visuals = []

    # 1 Age group (bar)
    if "age group" in fdf.columns:
        visuals.append(px.bar(fdf["age group"].value_counts().reset_index(),
                              x="index", y="age group", title="Age group counts").update_layout(height=300))

    # 2 Live in UAE (pie)
    if "live in uae" in fdf.columns:
        visuals.append(px.pie(fdf, names="live in uae", title="Live in UAE distribution").update_layout(height=300))

    # 3 Time using (bar)
    if "time of using luxury skincare" in fdf.columns:
        visuals.append(px.bar(fdf["time of using luxury skincare"].value_counts().reset_index(),
                              x="index", y="time of using luxury skincare", title="Time using luxury skincare").update_layout(height=300))

    # 4–13 Ten attribute histograms
    nums = [c for c in NUMERIC_CANDIDATES if c in fdf.columns]
    for c in nums[:10]:
        visuals.append(px.histogram(fdf, x=c, nbins=5, title=f"Distribution — {c}").update_layout(height=300))

    # 14 Correlation heatmap
    ch = corr_heatmap(fdf)
    if ch: visuals.append(ch)

    # 15 Scatter: purchase intention vs brand loyalty
    if "purchase intention" in fdf.columns and "brand loyalty" in fdf.columns:
        visuals.append(px.scatter(fdf, x="brand loyalty", y="purchase intention",
                                  title="Purchase intention vs Brand loyalty").update_layout(height=350))

    # 16 Box: would recommend by age group
    if "would recommend" in fdf.columns and "age group" in fdf.columns:
        visuals.append(px.box(fdf, x="age group", y="would recommend", title="Would recommend — by age group").update_layout(height=350))

    # 17 Box: purchase intention by age group
    if "purchase intention" in fdf.columns and "age group" in fdf.columns:
        visuals.append(px.box(fdf, x="age group", y="purchase intention", title="Purchase intention — by age group").update_layout(height=350))

    # 18 Violin: purchase intention by Live in UAE
    if "purchase intention" in fdf.columns and "live in uae" in fdf.columns:
        visuals.append(px.violin(fdf, x="live in uae", y="purchase intention", box=True, points="all",
                                 title="Purchase intention — by Live in UAE").update_layout(height=350))

    # 19 Stacked bar: age × live in UAE
    if "age group" in fdf.columns and "live in uae" in fdf.columns:
        visuals.append(stacked_bar(fdf, "age group", "live in uae", "Stacked: Age group × Live in UAE"))

    # 20 Heatmap: age × time using
    if "age group" in fdf.columns and "time of using luxury skincare" in fdf.columns:
        visuals.append(heat_crosstab(fdf, "age group", "time of using luxury skincare",
                                     "Heatmap: Age group × Time using"))

    # 21 Radar: top 8 attribute means
    if nums:
        means = fdf[nums].mean().dropna().sort_values(ascending=False)[:8]
        rad = radar_means(means, "Attribute means (top 8)")
        if rad: visuals.append(rad)

    # 22 SPLOM: 3–4 numeric metrics
    spl = [c for c in nums][:4]
    if len(spl) >= 3:
        visuals.append(px.scatter_matrix(fdf, dimensions=spl, title=f"Scatter matrix — {', '.join(spl)}").update_layout(height=600))

    # 23 PCA (NumPy)
    pca_df = pca_numpy(fdf, n_components=2)
    if pca_df is not None:
        visuals.append(px.scatter(pca_df, x="PC1", y="PC2", title="PCA (NumPy) projection").update_layout(height=400))

    # Render in 2-column grid
    for i in range(0, len(visuals), 2):
        cols = st.columns(2)
        if i < len(visuals):
            cols[0].plotly_chart(visuals[i], use_container_width=True)
        if i+1 < len(visuals):
            cols[1].plotly_chart(visuals[i+1], use_container_width=True)

    st.subheader("Data preview")
    st.dataframe(fdf.head(50), use_container_width=True)

else:
    # Compare brands
    c = st.columns(2)
    with c[0]:
        brand_a = st.selectbox("Brand A", sheet_names, index=0, key="ba")
    with c[1]:
        brand_b = st.selectbox("Brand B", sheet_names, index=min(1,len(sheet_names)-1), key="bb")

    df_a = load_sheet(DATA_FILE, brand_a)
    df_b = load_sheet(DATA_FILE, brand_b)

    st.subheader(f"Comparing {brand_a} vs {brand_b}")
    k1,k2,k3 = st.columns(3)
    k1.metric(f"{brand_a} rows", df_a.shape[0])
    k2.metric(f"{brand_b} rows", df_b.shape[0])
    if "purchase intention" in df_a.columns and "purchase intention" in df_b.columns:
        pa = df_a["purchase intention"].mean()
        pb = df_b["purchase intention"].mean()
        k3.metric("Δ Purchase intention (A - B)", round(pa-pb,3))

    # 24 Side-by-side means table
    na = df_a.select_dtypes(include=["number"]).mean().rename(brand_a)
    nb = df_b.select_dtypes(include=["number"]).mean().rename(brand_b)
    st.dataframe(pd.concat([na, nb], axis=1).round(3))

    # 25 Grouped bars: top metric differences
    overlap = [c for c in na.index if c in nb.index]
    top_overlap = pd.Series({c: abs(na[c]-nb[c]) for c in overlap}).sort_values(ascending=False)[:6].index.tolist()
    if top_overlap:
        comp = pd.DataFrame({"metric": top_overlap,
                             brand_a: [na[c] for c in top_overlap],
                             brand_b: [nb[c] for c in top_overlap]})
        fig = go.Figure()
        fig.add_bar(x=comp["metric"], y=comp[brand_a], name=brand_a)
        fig.add_bar(x=comp["metric"], y=comp[brand_b], name=brand_b)
        fig.update_layout(barmode="group", title="Top metric differences", height=400, margin=dict(l=10,r=10,t=35,b=10))
        st.plotly_chart(fig, use_container_width=True)

    # 26 Dual correlations
    nums_a = df_a.select_dtypes(include=["number"]).columns.tolist()
    nums_b = df_b.select_dtypes(include=["number"]).columns.tolist()
    cc = st.columns(2)
    if len(nums_a)>=2:
        cc[0].plotly_chart(px.imshow(df_a[nums_a].corr(), text_auto=True, title=f"{brand_a} correlations"),
                           use_container_width=True)
    if len(nums_b)>=2:
        cc[1].plotly_chart(px.imshow(df_b[nums_b].corr(), text_auto=True, title=f"{brand_b} correlations"),
                           use_container_width=True)

    # 27 Dual PCA via NumPy
    pca_a = pca_numpy(df_a, 2)
    pca_b = pca_numpy(df_b, 2)
    cc2 = st.columns(2)
    if pca_a is not None:
        cc2[0].plotly_chart(px.scatter(pca_a, x="PC1", y="PC2", title=f"{brand_a} PCA (NumPy)"),
                            use_container_width=True)
    if pca_b is not None:
        cc2[1].plotly_chart(px.scatter(pca_b, x="PC1", y="PC2", title=f"{brand_b} PCA (NumPy)"),
                            use_container_width=True)
