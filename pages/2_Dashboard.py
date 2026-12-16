import streamlit as st

from app_model.db import connect_database
from app_model.records import CountryStats, get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

df = CountryStats(df).df          # adds cases_per_million and death_rate_percent

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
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

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Top 10 countries: {value}")
st.bar_chart(stats.top(value), x="country", y=value, horizontal=True, sort=f"-{value}")

st.subheader("Compare countries")
picked = st.multiselect("Choose countries", sorted(df["country"].dropna().unique()), max_selections=5)
if picked:
    table = stats.compare(picked)
    st.bar_chart(table, x="country", y=value)
    st.dataframe(table, hide_index=True)
