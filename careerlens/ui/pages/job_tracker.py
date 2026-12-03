"""Job Tracker page."""
from __future__ import annotations

import datetime as dt

import pandas as pd
import streamlit as st

from ... import config, database as db
from .. import charts, theme
from ..common import confirm_delete, flash, show_flash

STATUSES = config.APPLICATION_STATUSES


def _add_form() -> None:
    with st.expander("Add an opportunity", expanded=not db.list_opportunities()):
        with st.form("add_opp", clear_on_submit=True):
            a, b = st.columns(2)
            title = a.text_input("Job title *")
            company = b.text_input("Company")
            desc = st.text_area("Job description (optional)", height=100)
            c, d, e = st.columns(3)
            score = c.number_input("Match score (%)", 0.0, 100.0, value=None, placeholder="Unknown")
            status = d.selectbox("Status", STATUSES)
            applied = e.date_input("Date applied", value=None)
            notes = st.text_area("Notes", height=70)
            if st.form_submit_button("Save opportunity", type="primary"):
                try:
                    db.add_opportunity(title, company, desc, score, status, applied.isoformat() if applied else None, notes)
                    flash("Opportunity saved.")
                    st.rerun()
                except db.ValidationError as exc:
                    st.error(str(exc))


def render() -> None:
    theme.page_header("Job Tracker", "Track every opportunity from first interest to offer. Edit status, dates and notes directly in the table.")
    show_flash()
    _add_form()
    opps = db.list_opportunities()
    if not opps:
        theme.empty_state("No opportunities yet", "Add one above, or use 'Add to tracker' in Job Analyzer / Job Matching.")
        return
    df = pd.DataFrame(opps)
    df["match_score"] = pd.to_numeric(df["match_score"], errors="coerce")  # unknown scores become NaN
    counts = {s: int((df["status"] == s).sum()) for s in STATUSES}
    cols = st.columns(6)
    for col, s_ in zip(cols, STATUSES):
        col.markdown(theme.stat_card(s_, counts[s_]), unsafe_allow_html=True)
    st.write("")

    f1, f2, f3 = st.columns([2, 2, 1.5])
    sel = f1.multiselect("Filter by status", STATUSES, default=STATUSES)
    query = f2.text_input("Search title or company")
    min_score = f3.slider("Min match %", 0, 100, 0)
    view = df[df["status"].isin(sel)]
    if query.strip():
        q = query.strip().lower()
        view = view[view["title"].str.lower().str.contains(q, na=False, regex=False) | view["company"].fillna("").str.lower().str.contains(q, regex=False)]
    if min_score:
        view = view[view["match_score"].fillna(-1) >= min_score]

    l, r = st.columns(2)
    l.plotly_chart(charts.status_donut(counts), width="stretch", config={"displayModeBar": False})
    dated = df[df["date_applied"].notna() & (df["date_applied"] != "")]
    if len(dated):
        by_day = dated.groupby("date_applied").size()
        r.plotly_chart(charts.timeline_bar(list(by_day.index), [int(x) for x in by_day.values]), width="stretch", config={"displayModeBar": False})
    else:
        r.caption("Add a 'date applied' to see your application timeline.")
    scored = df[df["match_score"].notna()]
    if len(scored):
        st.caption(f"Average match score of tracked jobs: {scored['match_score'].mean():.0f}%")

    st.markdown("#### Opportunities")
    st.caption(f"Showing {len(view)} of {len(df)}. Edit Status, Date applied or Notes, then press Save changes.")
    table = pd.DataFrame({
        "ID": view["id"], "Title": view["title"], "Company": view["company"].fillna(""),
        "Match %": view["match_score"].round(0), "Status": view["status"],
        "Date applied": pd.to_datetime(view["date_applied"], errors="coerce").dt.date, "Notes": view["notes"].fillna(""),
        "Demo": view["is_demo"].astype(bool)})
    edited = st.data_editor(table, hide_index=True, width="stretch", key="opp_editor", disabled=["ID", "Title", "Company", "Match %", "Demo"],
                            column_config={"Status": st.column_config.SelectboxColumn(options=STATUSES, required=True),
                                           "Date applied": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                           "Match %": st.column_config.NumberColumn(format="%d%%"),
                                           "Demo": st.column_config.CheckboxColumn(help="Demo sample entry")})
    if st.button("Save changes", type="primary"):
        changed = 0
        orig = table.set_index("ID")
        for _, row in edited.iterrows():
            o = orig.loc[row["ID"]]
            new_date = row["Date applied"]
            new_date = None if (new_date is None or pd.isna(new_date)) else (new_date.isoformat() if isinstance(new_date, (dt.date, dt.datetime)) else str(new_date))
            old_date = None if (o["Date applied"] is None or pd.isna(o["Date applied"])) else o["Date applied"].isoformat()
            if row["Status"] != o["Status"] or new_date != old_date or (row["Notes"] or "") != (o["Notes"] or ""):
                try:
                    db.update_opportunity(int(row["ID"]), status=row["Status"], date_applied=new_date, notes=row["Notes"] or "")
                    changed += 1
                except db.ValidationError as exc:
                    st.error(f"ID {row['ID']}: {exc}")
        if changed:
            flash(f"Saved changes to {changed} opportunity(ies).")
            st.rerun()
        else:
            st.info("No changes to save.")

    with st.expander("Delete an opportunity"):
        by_id = {o["id"]: o for o in opps}
        oid = st.selectbox("Opportunity", list(by_id), format_func=lambda i: f"{by_id[i]['title']} - {by_id[i]['company'] or 'no company'} ({by_id[i]['status']})")
        if confirm_delete("Delete opportunity", "del_opp"):
            db.delete_opportunity(oid)
            flash("Opportunity deleted.")
            st.rerun()
