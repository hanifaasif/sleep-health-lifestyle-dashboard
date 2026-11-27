from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Sleep Health Dashboard",
    page_icon="🌙",
    layout="wide",
)

st.title("Sleep Health & Lifestyle Dashboard")
st.caption("Sleep disorder ke mutabiq sleep duration aur stress level ka jaiza.")

csv_path = Path(__file__).with_name("Sleep_health_and_lifestyle_dataset.csv")
if not csv_path.is_file():
    st.error(f"Dataset file nahi mili: {csv_path.name}")
    st.stop()

data = pd.read_csv(csv_path)

required_columns = {"Sleep Disorder", "Sleep Duration", "Stress Level"}
missing_columns = required_columns.difference(data.columns)
if missing_columns:
    st.error(f"Dataset mein required columns nahi hain: {', '.join(sorted(missing_columns))}")
    st.stop()

disorder = data["Sleep Disorder"].astype("string").str.strip()
disorder = disorder.mask(disorder.eq(""), pd.NA).fillna("No Disorder")
disorder = disorder.mask(disorder.str.casefold().eq("none"), "No Disorder")
data["Sleep Disorder"] = disorder

data["Sleep Duration"] = pd.to_numeric(data["Sleep Duration"], errors="coerce")
data["Stress Level"] = pd.to_numeric(data["Stress Level"], errors="coerce")

summary = (
    data.groupby("Sleep Disorder", as_index=False)
    .agg(
        People=("Sleep Disorder", "size"),
        **{
            "Average Sleep Duration (hours)": ("Sleep Duration", "mean"),
            "Average Stress Level": ("Stress Level", "mean"),
        },
    )
    .sort_values("Sleep Disorder")
)

col1, col2, col3 = st.columns(3)
col1.metric("Total Records", f"{len(data):,}")
col2.metric("Average Sleep Duration", f"{data['Sleep Duration'].mean():.1f} hours")
col3.metric("Average Stress Level", f"{data['Stress Level'].mean():.1f} / 10")

st.subheader("Sleep Duration aur Stress Level ki Table")
st.dataframe(
    summary.style.format(
        {
            "Average Sleep Duration (hours)": "{:.2f}",
            "Average Stress Level": "{:.2f}",
        }
    ),
    width="stretch",
    hide_index=True,
)

st.subheader("Sleep Disorder vs Average Stress Level")
st.bar_chart(
    summary,
    x="Sleep Disorder",
    y="Average Stress Level",
    x_label="Sleep Disorder",
    y_label="Average Stress Level",
    color="#5B7CFA",
)
