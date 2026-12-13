# TradeScope

An interactive dashboard for exploring how tariff actions relate to market, sector, currency, trade, and inflation indicators. Built with Streamlit, Pandas, and Plotly.

> The supplied datasets describe trade and economic indicators; this project does not process personal bank statements or provide financial advice.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The app reads CSVs from `data/` when available, or from the repository root, and opens at `http://localhost:8501`.

## Dashboard sections

- **Overview:** tariff and market summary, sector performance, and recent actions.
- **Markets & sectors:** stock indices, sector performance, and currency movements.
- **Tariff timeline:** searchable filters, tariff details, and CSV export.
- **Trade & inflation:** annual trade and inflation trends.

## Deploy with Streamlit Community Cloud

Push this repository to GitHub, then create an app at [share.streamlit.io](https://share.streamlit.io/) by selecting this repository, its branch, and `app.py` as the entry point.
