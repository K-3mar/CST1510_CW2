from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.records import CountryStats, get_all_records, has_records_table, load_csv
from app_model.schema import create_user_table
from app_model.session import init_session, log_in
from app_model.ui import show_header, style_page
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="COVID-19 Cases per Country", page_icon="🦠", layout="wide")
init_session()
style_page()

conn = connect_database()
create_user_table(conn)
if not has_records_table(conn):          # first run, e.g. on Streamlit Cloud
    load_csv(conn, Path(__file__).parent / "DATA" / "raw.csv")
conn.close()


def home():
    """The Home page: the login forms, or the summary and quick links once logged in."""
    conn = connect_database()
    st.title("COVID-19 Cases per Country")

    if st.session_state["logged_in"]:
        st.caption(f"Welcome, {st.session_state['username']}.")
        stats = CountryStats(get_all_records(conn))
        c1, c2, c3 = st.columns(3)
        c1.metric("Countries", len(stats.df), border=True)
        c2.metric("Total cases", f"{stats.total('cases'):,}", border=True)
        c3.metric("Total deaths", f"{stats.total('deaths'):,}", border=True)

        cards = [
            ("pages/1_Data.py", "📋 Data", "Search, filter and sort every country."),
            ("pages/2_Dashboard.py", "📊 Dashboard", "Totals, top 10 and country comparison."),
            ("pages/3_Manage.py", "🛠️ Manage", "Add, edit and delete rows, or refresh the data."),
            ("pages/4_Ask_AI.py", "💬 Ask AI", "Ask questions about the dataset."),
        ]
        for column, (page, label, text) in zip(st.columns(4), cards):
            with column.container(border=True, height=120):
                st.page_link(page, label=label)
                st.caption(text)

        st.subheader("Top 5 countries by cases")
        st.bar_chart(stats.top("cases", 5), x="country", y="cases", horizontal=True, sort="-cases", height=230,
                      x_label="", y_label="")
    else:
        st.caption("Explore, compare and manage country statistics from disease.sh.")
        intro, forms = st.columns([1, 1], gap="large")
        intro.markdown(
            "#### What you can do here\n"
            "- 📋 Search and sort cases and deaths for every country\n"
            "- 📊 See totals, the top 10 and compare countries\n"
            "- 🛠️ Add, edit and delete records\n\n"
            "Register for free, or log in, to unlock the pages."
        )
        with forms.container(border=True):
            login_tab, register_tab = st.tabs(["Log in", "Register"])

            with login_tab:
                with st.form("login_form"):
                    username = st.text_input("Username")
                    password = st.text_input("Password", type="password")
                    submitted = st.form_submit_button("Log in", width="stretch")
                if submitted:
                    ok, message = login_user(conn, username, password)
                    if ok:
                        user = get_user(conn, username.strip())
                        log_in(user[1], user[3])          # the username and role stored in the database
                        st.rerun()
                    else:
                        st.error(message)

            with register_tab:
                with st.form("register_form"):
                    new_name = st.text_input("Choose a username")
                    new_password = st.text_input("Choose a password (8+ characters)", type="password")
                    confirm = st.text_input("Confirm password", type="password")
                    registered = st.form_submit_button("Register", width="stretch")
                if registered:
                    if new_password != confirm:
                        st.error("The two passwords do not match.")
                    else:
                        ok, message = register_user(conn, new_name, new_password)
                        if ok:
                            st.success(message)
                        else:
                            st.error(message)

    conn.close()


# The menu only lists the pages you are allowed to open.
if st.session_state["logged_in"]:
    pages = [
        st.Page(home, title="Home", icon="🏠", default=True),
        st.Page("pages/1_Data.py", title="Data", icon="📋"),
        st.Page("pages/2_Dashboard.py", title="Dashboard", icon="📊"),
        st.Page("pages/3_Manage.py", title="Manage", icon="🛠️"),
        st.Page("pages/4_Ask_AI.py", title="Ask AI", icon="💬"),
    ]
else:
    pages = [st.Page(home, title="Log in", icon="🔒", default=True)]

page = st.navigation(pages, position="top")
show_header()
page.run()
