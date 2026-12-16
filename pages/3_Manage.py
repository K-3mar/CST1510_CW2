import pandas as pd
import streamlit as st

from fetch_data import RAW_FILE, URL, PARAMS, RECORDS_KEY, get_data, make_table, save_data, tidy_data

from app_model.db import connect_database
from app_model.records import add_record, check_record, delete_record, get_all_records, get_columns, load_csv, update_record
from app_model.session import require_login

require_login()

st.title("Manage the data")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}
name_of = dict(zip(df["row_id"], df["country"]))          # row_id -> country, so you pick a name, not a number

add_tab, edit_tab, delete_tab, update_tab = st.tabs(["Add a row", "Edit a value", "Delete a row", "Update data"])

with add_tab:
    with st.form("add_form", border=False):
        values = {}
        text_columns = [c for c in columns if not is_number[c]]
        number_columns = [c for c in columns if is_number[c]]
        for group in (text_columns, number_columns):          # text boxes on one row, numbers on the next
            for box, column in zip(st.columns(len(group)), group):
                if is_number[column]:
                    values[column] = box.number_input(column, min_value=0, step=1)
                else:
                    values[column] = box.text_input(column)
        if st.form_submit_button("Add row"):
            problem = check_record(values)
            if problem:
                st.error(problem)
            else:
                add_record(conn, values)
                st.success("Row added.")

with edit_tab:
    pick_country, pick_column, pick_value = st.columns(3)
    row_id = pick_country.selectbox("Country", list(name_of), format_func=name_of.get, key="edit_id")
    column = pick_column.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = pick_value.number_input("New value", min_value=0, step=1, key="edit_number")
    else:
        new_value = pick_value.text_input("New value", key="edit_text")
    if st.button("Save change"):
        problem = check_record({column: new_value})
        if problem:
            st.error(problem)
        elif update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    pick_delete, confirm_box = st.columns(2, vertical_alignment="bottom")
    delete_id = pick_delete.selectbox("Country to delete", list(name_of), format_func=name_of.get, key="delete_id")
    sure = confirm_box.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

with update_tab:
    st.write("Download the latest figures from disease.sh. This **replaces** the table, including your own edits.")
    slot = st.empty()          # the button and the progress bar take turns in this one spot
    if slot.button("Update from disease.sh", key="update_data"):
        bar = slot.progress(10, text="Asking the API...")
        data = get_data(URL, PARAMS)
        if data is None:
            st.session_state["update_message"] = ("error", "Could not reach the API. Nothing was changed.")
        else:
            bar.progress(50, text="Cleaning the data...")
            table = tidy_data(make_table(data, RECORDS_KEY))
            bar.progress(80, text="Saving...")
            save_data(table, RAW_FILE)
            load_csv(conn, RAW_FILE)
            st.session_state["update_message"] = ("success", f"Loaded {len(table)} countries.")
        st.rerun()          # the progress bar turns back into the button
    if "update_message" in st.session_state:
        kind, text = st.session_state.pop("update_message")
        (st.success if kind == "success" else st.error)(text)

conn.close()
