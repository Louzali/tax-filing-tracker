# Tax Filing Tracker

A dashboard for a tax team that files hundreds of returns: what is overdue, what is due in the next 14 days, and how each team is doing on deadlines.

- Status rules and team KPIs are written in SQL (`tracker.py`)
- Streamlit and Plotly show the counts, a chart by filing type and a list of filings to act on
- The reporting date can be moved to see what is coming up

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
pytest -q      # status rules, totals and a render test
```

Client names and dates are generated.

## Stack

SQL (SQLite), Python (pandas), Streamlit, Plotly
