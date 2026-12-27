"""Data and SQL behind the dashboard."""
import sqlite3

import numpy as np
import pandas as pd

STATUS_SQL = """
SELECT f.*,
       CAST(julianday(due_date) - julianday(:today) AS INTEGER) AS days_left,
       CASE
           WHEN filed_on IS NOT NULL AND filed_on > due_date THEN 'Filed late'
           WHEN filed_on IS NOT NULL THEN 'Filed on time'
           WHEN due_date < :today THEN 'Overdue'
           WHEN julianday(due_date) - julianday(:today) <= 14 THEN 'Due in 14 days'
           ELSE 'Open'
       END AS status
FROM filings f
"""
TEAM_SQL = f"""
SELECT team, COUNT(*) AS filings,
       SUM(status = 'Overdue') AS overdue,
       SUM(status = 'Due in 14 days') AS due_soon,
       ROUND(100.0 * SUM(status = 'Filed on time') / NULLIF(SUM(filed_on IS NOT NULL), 0), 1) AS on_time_pct,
       ROUND(AVG(hours), 1) AS avg_hours
FROM ({STATUS_SQL}) GROUP BY team ORDER BY overdue DESC, team
"""


def sample(seed: int = 5, today: str = "2026-11-30") -> pd.DataFrame:
    rng = np.random.default_rng(seed); n = 260
    due = pd.Timestamp("2026-07-31") + pd.to_timedelta(rng.integers(0, 200, n), "D")
    kind = rng.choice(["VAT", "Corporate tax", "CbCR", "FATCA/CRS"], n, p=[.5, .3, .08, .12])
    filed = due + pd.to_timedelta(rng.normal(-6, 6, n).round(), "D")
    filed = filed.where((filed <= pd.Timestamp(today)) & (rng.random(n) > .05))
    return pd.DataFrame({"filing_id": range(1, n + 1), "client": [f"Client {i:03d}" for i in rng.integers(1, 90, n)],
                         "filing": kind, "team": rng.choice(["Funds", "Corporate", "Private equity"], n),
                         "due_date": due.strftime("%Y-%m-%d"), "filed_on": pd.Series(filed).dt.strftime("%Y-%m-%d"),
                         "hours": rng.gamma(4, 1.6, n).round(1)})


def connect(df: pd.DataFrame) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:", check_same_thread=False)
    df.to_sql("filings", con, index=False)
    return con


def filings(con, today: str) -> pd.DataFrame:
    return pd.read_sql(STATUS_SQL, con, params={"today": today})


def by_team(con, today: str) -> pd.DataFrame:
    return pd.read_sql(TEAM_SQL, con, params={"today": today})
