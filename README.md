<div align="center">

# COVID-19 Cases per Country

**A Streamlit app for searching, comparing and managing COVID-19 cases and deaths by country.**

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Live App](https://okcw2cst1510.streamlit.app/)

</div>

---

## About

This app shows COVID-19 cases and deaths for around 230 countries. You register, log in, then search the data, look at charts, compare countries and add, edit or delete rows. The data comes from [disease.sh](https://disease.sh/v3/covid-19/countries) and is stored in a SQLite database.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – search, filter by continent, sort and download as CSV
- **Dashboard** – totals, charts, top 10 countries, comparing up to 5 countries and a country profile (rank and difference from the average)
- **Extra statistics** – cases per million people and death rate
- **AI chat page** – ask questions about the data using Groq or OpenAI (optional, needs an API key)
- **External data** – fetched from the disease.sh API, with an Update data button on the Manage page

## Tech Stack

| Area     | Tools                           |
| -------- | ------------------------------- |
| Language | Python 3.10+                    |
| Web app  | Streamlit                       |
| Database | SQLite                          |
| Security | bcrypt, Streamlit secrets       |
| Data     | pandas, requests                |
| AI       | OpenAI library (used with Groq) |
| Testing  | pytest                          |

## Getting Started

**Prerequisites:** Python 3.10+ and Git.

### 1. Clone the repository

Open PowerShell or the VS Code terminal and run:

```powershell
git clone https://github.com/K-3mar/CST1510_CW2.git
cd CST1510_CW2
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install the required packages

```powershell
python -m pip install -r requirements.txt
```

### 4. Prepare the data

The project includes `DATA/raw.csv`, so the application can load the data automatically when it starts.

To download the latest data from the API, run:

```powershell
python fetch_data.py
```

To load the CSV data into the database manually, run:

```powershell
python load_data.py
```

**Note:** These two data commands are optional. Running `load_data.py` replaces the existing records table, so any records added or edited through the Manage page will be lost.

### 5. Run the application

```powershell
streamlit run main.py
```

The application will open in your web browser. Register an account or log in to access the different pages.

### Configuration

Only the AI chat page needs an API key. It is stored in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
AI_API_KEY = "your-key-here"
```

Get a free key from [Groq](https://console.groq.com) or use an OpenAI key. The provider is set by `AI_PROVIDER` in `app_model/ai.py`. Without a key the AI page shows instructions and the rest of the app works as normal.

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to search, filter and sort the data.
3. Open the **Dashboard** to see charts and compare countries.
4. Open the **Manage** page to add, edit or delete records, or to update the data from the API.
5. Open the **Ask AI** page to ask questions about the data.

## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (menu, home, login / register)
├── pages/
│   ├── 1_Data.py        # Search, filter, sort, download
│   ├── 2_Dashboard.py   # Metrics and charts
│   ├── 3_Manage.py      # Add, edit, delete, update data
│   └── 4_Ask_AI.py      # AI chat assistant
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Table definitions
│   ├── users.py         # Hashing, registration and login
│   ├── records.py       # CRUD functions, input checks, CountryStats class
│   ├── session.py       # Login state and page protection
│   ├── ui.py            # Page styling and user menu
│   └── ai.py            # Asks the AI about the data
├── tests/
│   └── test_projects.py # Automatic tests
├── DATA/                # raw.csv (in Git) and app.db (created locally, not in Git)
├── fetch_data.py        # Downloads data from the API
├── load_data.py         # Loads the CSV into SQLite
├── .streamlit/
│   ├── config.toml      # Colour theme
│   └── secrets.toml     # API key (not committed)
├── requirements.txt
├── .gitignore
└── README.md
```

## Testing

Run this from the project folder:

```powershell
python -m pytest
```

The tests use temporary databases and fake AI and network calls, so they do not need an internet connection or API key. They cover user registration and login, incorrect passwords, duplicate usernames, password hashing, database operations, searching, input validation, AI responses and API failures.

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored. Passwords over bcrypt's 72-byte limit are refused.
- All SQL uses **parameterised queries** (`?` placeholders) to prevent SQL injection. Column names are checked against the table's real columns.
- The API key is kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages call `require_login()`, which checks `st.session_state` and redirects logged-out users to the login page.
- Input is checked before saving, and API or database errors show a message instead of crashing the app.

## Deployment

To deploy on **Streamlit Community Cloud**:

1. Push the repository to GitHub. `DATA/raw.csv` must be included. `secrets.toml` and `app.db` must not be.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io), pick the `main` branch and select `main.py`.
3. Under _Advanced settings → Secrets_, paste `AI_API_KEY = "your-key-here"` (optional).

Cloud storage is temporary, so accounts and edits can be lost when the app restarts.

## Troubleshooting

| You see                              | Fix                                                                                         |
| ------------------------------------ | ------------------------------------------------------------------------------------------- |
| "The database has no data yet"       | Run `python load_data.py`, or restart the app so it builds the database from `DATA/raw.csv` |
| `ModuleNotFoundError: app_model`     | Run the command from the project folder                                                     |
| AI page shows key instructions       | Add `.streamlit/secrets.toml` as described above and restart                                |
| Logged out after refreshing the page | Expected. The login only lasts for the browser session                                      |

## Author

**Omar Al Kadiri** · M01152046 · [GitHub](https://github.com/K-3mar)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [disease.sh](https://disease.sh/) COVID-19 API
- **Libraries:** [requests](https://docs.python-requests.org/en/latest/index.html), [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/)
- **Generative AI:** ChatGPT and Claude were used for debugging support and ideas for additional features. ChatGPT also helped create diagrams for the project report.
