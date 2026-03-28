import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="AI Analytics Dashboard", layout="wide")

st.title("📦 E-commerce Sales Analytics Dashboard")
st.markdown("Upload your dataset and explore insights interactively")

# -------------------------------
# LOAD DATA
# -------------------------------
def load_data(file):
    try:
        return pd.read_csv(file, encoding="utf-8")
    except:
        try:
            return pd.read_csv(file, encoding="latin1")
        except:
            return pd.read_csv(file, encoding="cp1252", encoding_errors="ignore")

# -------------------------------
# CLEAN DATA
# -------------------------------
def clean_data(df):
    df = df.drop_duplicates()

    df.columns = df.columns.str.strip()

    num_cols = df.select_dtypes(include=['number']).columns
    df[num_cols] = df[num_cols].fillna(df[num_cols].mean())

    cat_cols = df.select_dtypes(include=['object']).columns
    df[cat_cols] = df[cat_cols].fillna("Unknown")

    return df

# -------------------------------
# DETECT COLUMNS
# -------------------------------
def detect_columns(df):

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

    date_col = None
    for col in df.columns:
        if "date" in col.lower() or "time" in col.lower():
            date_col = col
            break

    return numeric_cols, categorical_cols, date_col

# -------------------------------
# SAFE CHART
# -------------------------------
def create_chart(df, x, y, chart_type):

    try:

        if len(y) > 1:
            df = df.groupby(x)[y].sum().reset_index()

        if chart_type == "Auto":

            if "date" in x.lower():
                return px.line(df, x=x, y=y)

            elif len(y) > 1:
                return px.bar(df, x=x, y=y, barmode="group")

            else:
                return px.bar(df, x=x, y=y)

        elif chart_type == "Bar":
            return px.bar(df, x=x, y=y, barmode="group")

        elif chart_type == "Line":
            return px.line(df, x=x, y=y)

        elif chart_type == "Scatter":
            return px.scatter(df, x=x, y=y)

    except Exception as e:
        st.error(f"Chart Error: {e}")
        return None

# -------------------------------
# MAIN APP
# -------------------------------
uploaded_file = st.file_uploader("📂 Upload CSV", type=["csv"])

if uploaded_file:

    df = load_data(uploaded_file)
    df = clean_data(df)

    numeric_cols, categorical_cols, date_col = detect_columns(df)

    # -------------------------------
    # SIDEBAR FILTERS
    # -------------------------------
    st.sidebar.header("🔍 Filters")

    filtered_df = df.copy()

    for col in categorical_cols[:4]:

        unique_vals = df[col].dropna().unique()

        if len(unique_vals) < 50:

            selected = st.sidebar.multiselect(
                col,
                options=unique_vals,
                default=unique_vals
            )

            filtered_df = filtered_df[filtered_df[col].isin(selected)]

    # -------------------------------
    # DATA PREVIEW
    # -------------------------------
    with st.expander("📄 Data Preview"):
        st.dataframe(filtered_df.head())

    # -------------------------------
    # KPI SECTION
    # -------------------------------
    st.subheader("📊 Key Metrics")

    if numeric_cols:
        cols = st.columns(len(numeric_cols))

        for i, col in enumerate(numeric_cols):
            cols[i].metric(col, round(filtered_df[col].sum(), 2))

    # -------------------------------
    # AUTO DASHBOARD
    # -------------------------------
    st.subheader("📈 Trend Analysis")

    if date_col and numeric_cols:
        fig = px.line(filtered_df, x=date_col, y=numeric_cols[0])
        st.plotly_chart(fig, use_container_width=True)

    # -------------------------------
    # CUSTOM CHART BUILDER
    # -------------------------------
    st.subheader("📊 Build Your Chart")

    col1, col2, col3 = st.columns(3)

    with col1:
        x = st.selectbox("X-axis", filtered_df.columns)

    with col2:
        y = st.multiselect("Y-axis", numeric_cols)

    with col3:
        chart_type = st.selectbox("Chart", ["Auto", "Bar", "Line", "Scatter"])

    if x and y:
        fig = create_chart(filtered_df, x, y, chart_type)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    # -------------------------------
    # DISTRIBUTION
    # -------------------------------
    st.subheader("📊 Distribution")

    col = st.selectbox("Select column", numeric_cols)

    if col:
        if len(filtered_df) < 30:
            fig = px.bar(filtered_df, x=filtered_df.index, y=col)
        else:
            fig = px.histogram(filtered_df, x=col)

        st.plotly_chart(fig, use_container_width=True)

    # -------------------------------
    # CORRELATION HEATMAP
    # -------------------------------
    if len(numeric_cols) > 1:

        st.subheader("🔥 Correlation Heatmap")

        corr = filtered_df[numeric_cols].corr()

        fig = px.imshow(corr, text_auto=True)
        st.plotly_chart(fig, use_container_width=True)

    # -------------------------------
    # DOWNLOAD BUTTON
    # -------------------------------
    st.subheader("⬇ Download Filtered Data")

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="filtered_data.csv",
        mime="text/csv"
    )