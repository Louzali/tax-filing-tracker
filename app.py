"""streamlit run app.py"""
import plotly.express as px
import streamlit as st

from tracker import by_team, connect, filings, sample

COLORS = {"Overdue": "#c0392b", "Due in 14 days": "#e6a23c", "Open": "#9aa5b1", "Filed late": "#8e6bbf", "Filed on time": "#2e8b57"}

st.set_page_config(page_title="Tax filing tracker", layout="wide")
st.title("Tax filing tracker")
today = str(st.sidebar.date_input("Reporting date", value="2026-11-30"))
con = connect(sample())
df = filings(con, today)
teams = st.sidebar.multiselect("Team", sorted(df.team.unique()), default=sorted(df.team.unique()))
df = df[df.team.isin(teams)]

for col, s in zip(st.columns(4), ["Overdue", "Due in 14 days", "Open", "Filed late"]):
    col.metric(s, int((df.status == s).sum()))

counts = df.groupby(["filing", "status"], as_index=False).size()
st.plotly_chart(px.bar(counts, x="size", y="filing", color="status", orientation="h", color_discrete_map=COLORS,
                       labels={"size": "Filings", "filing": ""}, title="Status by type of filing"))
st.subheader("What needs attention")
st.dataframe(df[df.status.isin(["Overdue", "Due in 14 days"])].sort_values("due_date")[
    ["client", "filing", "team", "due_date", "days_left", "status"]], hide_index=True)
st.subheader("Teams")
st.dataframe(by_team(con, today).query("team in @teams"), hide_index=True)
