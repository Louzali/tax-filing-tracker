from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from tracker import by_team, connect, filings, sample


def test_status_rules():
    df = pd.DataFrame({"filing_id": range(5), "client": "c", "filing": "VAT", "team": "Funds", "hours": 1.0,
                       "due_date": ["2026-11-20", "2026-12-05", "2027-03-01", "2026-11-01", "2026-11-01"],
                       "filed_on": [None, None, None, "2026-11-03", "2026-10-30"]})
    assert filings(connect(df), "2026-11-30").status.tolist() == ["Overdue", "Due in 14 days", "Open", "Filed late", "Filed on time"]


def test_team_table_covers_every_filing():
    con = connect(sample())
    assert by_team(con, "2026-11-30").filings.sum() == 260
    assert by_team(con, "2026-11-30").overdue.sum() == (filings(con, "2026-11-30").status == "Overdue").sum() > 0


def test_dashboard_renders():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app.py"), default_timeout=30).run()
    assert not app.exception and len(app.metric) == 4
