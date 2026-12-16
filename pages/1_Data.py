import streamlit as st

from app_model.db import connect_database
from app_model.records import CountryStats, count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

require_login()

st.title("Data")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search, filter and sort: one box at the top
with st.container(border=True):
    search_col, column_col, sort_col, order_col = st.columns([3, 1.4, 1.4, 1.6])
    search_text = search_col.text_input("Search", placeholder="Type a country name...")
    search_column = column_col.selectbox("Search in", get_columns(conn))
    if search_text:
        df = search_records(conn, search_column, search_text)

    if "continent" in df.columns:
        continents = st.pills("Continent (none selected = all)", sorted(df["continent"].dropna().unique()),
                              selection_mode="multi")
        if continents:
            df = df[df["continent"].isin(continents)]

    df = CountryStats(df).df          # adds cases_per_million and death_rate_percent
    sort_options = [c for c in df.columns if c != "row_id"]
    sort_column = sort_col.selectbox("Sort by", sort_options, index=sort_options.index("cases") if "cases" in sort_options else 0)
    order = order_col.segmented_control("Order", ["Highest", "Lowest"], default="Highest")
    df = df.sort_values(sort_column, ascending=(order == "Lowest"))

st.caption(f"Showing {len(df)} of {count_records(conn)} countries")
st.dataframe(
    df.drop(columns="row_id"),
    hide_index=True,
    width="stretch",
    height=520,
    column_config={
        "country": "Country",
        "continent": "Continent",
        "cases": st.column_config.NumberColumn("Cases", format="localized"),
        "deaths": st.column_config.NumberColumn("Deaths", format="localized"),
        "population": st.column_config.NumberColumn("Population", format="localized"),
        "cases_per_million": st.column_config.NumberColumn("Cases per million", format="localized"),
        "death_rate_percent": st.column_config.NumberColumn("Death rate", format="%.2f%%"),
    },
)
st.download_button("Download these rows (CSV)", df.to_csv(index=False), "covid_filtered.csv", "text/csv")
conn.close()
