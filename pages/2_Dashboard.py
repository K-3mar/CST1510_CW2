import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import CountryStats, get_all_records
from app_model.session import require_login

require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

df = CountryStats(df).df          # adds cases_per_million and death_rate_percent

# choose what to look at (at the top of the page, not hidden in a sidebar)
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

with st.container(border=True):
    pick_group, pick_measure = st.columns(2)
    start = text_columns.index("continent") if "continent" in text_columns else 0          # grouping by country gives 231 tiny bars
    category = pick_group.selectbox("Group by", text_columns, index=start)
    value = pick_measure.selectbox("Measure", number_columns, index=number_columns.index("cases") if "cases" in number_columns else 0)

    choices = sorted(df[category].dropna().unique())
    with st.expander(f"Choose which {category} values to include"):
        chosen = st.multiselect(f"Include these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
stats = CountryStats(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Countries", len(df), border=True)
c2.metric("Total cases", f"{stats.total('cases'):,}", border=True)
c3.metric("Total deaths", f"{stats.total('deaths'):,}", border=True)
c4.metric(f"Average {value}", f"{df[value].mean():,.2f}", border=True)

# charts, one tab each
overview_tab, top_tab, compare_tab, profile_tab = st.tabs(["Overview", "Top 10", "Compare countries", "Country profile"])

with overview_tab:
    left, right = st.columns(2)
    left.subheader(f"Rows per {category}")
    left.bar_chart(df[category].value_counts(), height=320)
    right.subheader(f"Average {value} per {category}")
    right.bar_chart(df.groupby(category)[value].mean(), height=320)

with top_tab:
    st.subheader(f"Top 10 countries: {value}")
    st.bar_chart(stats.top(value), x="country", y=value, horizontal=True, sort=f"-{value}", height=380)

with compare_tab:
    picked = st.multiselect("Choose up to 5 countries", sorted(df["country"].dropna().unique()), max_selections=5)
    if picked:
        table = stats.compare(picked)
        st.bar_chart(table, x="country", y=value, height=320)
        st.dataframe(table, hide_index=True, width="stretch")
    else:
        st.info("Pick two or more countries to compare them.")

with profile_tab:
    country = st.selectbox("Choose a country", sorted(df["country"].dropna().unique()))
    row = df[df["country"] == country].iloc[0]


    def versus_average(column):
        """How far this country is from the average of the countries shown, as a text like '+12% vs average'."""
        average = df[column].mean()
        if pd.isna(row[column]) or not average:
            return None
        return f"{(row[column] - average) / average * 100:+.0f}% vs average"


    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Cases", f"{row['cases']:,.0f}", versus_average("cases"), delta_color="inverse", border=True)
    p2.metric("Deaths", f"{row['deaths']:,.0f}", versus_average("deaths"), delta_color="inverse", border=True)
    p3.metric("Cases per million", "-" if pd.isna(row["cases_per_million"]) else f"{row['cases_per_million']:,.0f}",
              versus_average("cases_per_million"), delta_color="inverse", border=True)
    p4.metric("Death rate", "-" if pd.isna(row["death_rate_percent"]) else f"{row['death_rate_percent']:.2f}%",
              versus_average("death_rate_percent"), delta_color="inverse", border=True)

    rank_cases, rank_deaths = stats.rank(country, "cases"), stats.rank(country, "deaths")
    st.caption(f"Ranks #{rank_cases} for cases and #{rank_deaths} for deaths out of {len(df)} countries shown.")
