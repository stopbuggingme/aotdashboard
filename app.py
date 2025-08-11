import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Art of Time – FY26 YTD Dashboard", page_icon="⌚", layout="wide")
st.title("Art of Time – FY26 YTD Dashboard (Apr–Jul 2025)")
st.caption("Hosted on Streamlit. Upload your latest Excel files any time to refresh.")

@st.cache_data
def load_base():
    return pd.read_csv("AOT_FY26_YTD_dashboard_base.csv")

df = load_base()

st.sidebar.header("Data Refresh (optional)")
uploaded_summary = st.sidebar.file_uploader("Upload MIS_P&L_Jul'25.xlsx (or newer)", type=["xlsx"], key="pl")

def extract_from_summary(xls_summary: pd.ExcelFile) -> pd.DataFrame:
    sdf = xls_summary.parse("Summary")
    total_col = sdf.columns[-1]
    def get_total(label):
        row = sdf[sdf['Unnamed: 1'] == label]
        if not row.empty:
            return pd.to_numeric(row[total_col].iloc[0], errors='coerce')
        return None
    metrics = {
        "Net Revenue (Total Income)": get_total("Total Income (Credit)"),
        "Direct Income": get_total("Direct Income"),
        "Indirect Income": get_total("Indirect Income"),
        "Direct Expenses": get_total("Direct Expenses"),
        "Incentive": get_total("Incentive"),
        "Gross Profit": get_total("Gross Profit"),
        "GP %": get_total("GP %"),
        "Indirect Expenses": get_total("Indirect Expenses"),
        "Corporate Expense": get_total("Corporate Expense"),
        "Total Expense (Debit)": get_total("Total Expense (Debit)"),
        "EBITDA": get_total("EBITDA"),
        "EBITDA Margin": get_total("EBITDA Margin"),
        "Finance Expenses": get_total("Finance Expenses"),
        "Depreciation & Amortization": get_total("Depreciation & Amortization"),
        "Profit/(Loss) before tax": get_total("Profit/(Loss) before tax"),
        "Net Margin": get_total("Net Margin"),
    }
    out_df = pd.DataFrame([{"Metric": k, "FY26 YTD (Apr–Jul 2025)": v} for k, v in metrics.items()])
    return out_df

if uploaded_summary is not None:
    try:
        xls = pd.ExcelFile(uploaded_summary)
        df = extract_from_summary(xls)
        st.success("Data refreshed from uploaded P&L Summary sheet.")
    except Exception as e:
        st.error(f"Failed to parse Summary sheet: {e}")

# KPIs
kpi_cols = st.columns(4)
def fmt_num(x):
    try:
        if pd.isna(x): return "—"
        x = float(x)
        if abs(x) >= 1_00_00_000:
            return f"₹{x/1_00_00_000:,.2f} Cr"
        if abs(x) >= 1_00_000:
            return f"₹{x/1_00_000:,.2f} L"
        return f"₹{x:,.0f}"
    except:
        return str(x)

def get_metric(name):
    row = df[df['Metric'] == name]
    return row.iloc[0,1] if not row.empty else None

with kpi_cols[0]:
    st.metric("Net Revenue (YTD)", fmt_num(get_metric("Net Revenue (Total Income)")))
with kpi_cols[1]:
    st.metric("Gross Profit (YTD)", fmt_num(get_metric("Gross Profit")))
with kpi_cols[2]:
    gp = get_metric("GP %")
    st.metric("GP %", f"{gp:.2%}" if isinstance(gp, (int, float)) and pd.notna(gp) else "—")
with kpi_cols[3]:
    ebitda = get_metric("EBITDA")
    em = get_metric("EBITDA Margin")
    suffix = f" | {em:.2%}" if isinstance(em, (int, float)) and pd.notna(em) else ""
    st.metric("EBITDA (YTD)", fmt_num(ebitda) + suffix)

st.divider()

st.subheader("P&L Summary – FY26 YTD")
st.dataframe(df, hide_index=True)

non_pct = df[~df["Metric"].str.contains("Margin|%")].copy()
non_pct = non_pct.sort_values(by=non_pct.columns[1], ascending=False)

chart = (
    alt.Chart(non_pct)
    .mark_bar()
    .encode(
        x=alt.X('Metric:N', sort='-y', title='Metric'),
        y=alt.Y(non_pct.columns[1] + ':Q', title='Value'),
        tooltip=['Metric', non_pct.columns[1]]
    )
    .properties(height=420)
)
st.subheader("Financial Metrics")
st.altair_chart(chart, use_container_width=True)

st.caption("Tip: Upload the latest MIS_P&L file in the sidebar to refresh; the app reads the 'Summary' sheet totals.")