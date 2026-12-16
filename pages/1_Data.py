import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# continent filter
if "continent" in df.columns:
    continents = st.multiselect("Continents (leave empty for all)", sorted(df["continent"].dropna().unique()))
    if continents:
        df = df[df["continent"].isin(continents)]

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
st.download_button("Download these rows (CSV)", df.to_csv(index=False), "covid_filtered.csv", "text/csv")
conn.close()