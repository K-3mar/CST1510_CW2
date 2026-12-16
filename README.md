# COVID-19 Cases per Country

A Streamlit app to explore, compare and manage COVID-19 cases and deaths by country.

**Data:** [disease.sh](https://disease.sh/v3/covid-19/countries), saved to `DATA/raw.csv`. These are cumulative totals with no dates.

## Features
- Register and log in (bcrypt-hashed passwords); protected pages
- Search, continent filter, sort and CSV download
- Totals, continent charts, top 10, comparison of up to 5 countries
- Cases per million and death rate (deaths / reported cases)
- Add, edit and delete rows with input checks
- Optional AI questions about the data

**Built with:** Python, Streamlit, pandas, SQLite, bcrypt, requests, the OpenAI library, pytest.

## Run it
```
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python fetch_data.py            # optional: refresh the data
python load_data.py             # (re)build the records table; replaces your edits
streamlit run main.py
```
If the records table is missing, the app builds it from `DATA/raw.csv` when it starts.

## Ask AI key
Create `.streamlit/secrets.toml` containing `AI_API_KEY = "your key"`. It is in `.gitignore`: never upload it.

## Test
```
python -m pytest
```

## Structure
| Path | Job |
| --- | --- |
| `main.py`, `pages/` | the Streamlit app |
| `app_model/` | database, users, records and statistics, login state, AI |
| `fetch_data.py`, `load_data.py` | get the data and store it |
| `tests/` | automated tests |
| `.streamlit/config.toml` | the colour theme |

## Deploy (Streamlit Community Cloud)
1. Push to GitHub.
2. At share.streamlit.io create an app from the repository, main file `main.py`.
3. In the app's secrets settings add `AI_API_KEY = "..."`.

Cloud storage is temporary: accounts and edits can be lost when the app restarts.
