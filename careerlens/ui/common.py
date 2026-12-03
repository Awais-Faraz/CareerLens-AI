"""Helpers shared by all pages."""
from __future__ import annotations

import streamlit as st

from .. import database as db
from . import theme
from .navigation import go


def init_app() -> None:
    """Create the database once per browser session."""
    if not st.session_state.get("_db_ready"):
        db.init_db()
        st.session_state["_db_ready"] = True


def flash(message: str, kind: str = "success") -> None:
    """Remember a message to show after the next rerun."""
    st.session_state["_flash"] = (kind, message)


def show_flash() -> None:
    item = st.session_state.pop("_flash", None)
    if item:
        kind, msg = item
        {"success": st.success, "error": st.error, "warning": st.warning, "info": st.info}.get(kind, st.info)(msg)


def fmt_resume(r: dict) -> str:
    tag = "  [DEMO]" if r.get("is_demo") else ""
    return f"#{r['id']}  {r['filename']}  ({r['uploaded_at'][:10]}){tag}"


def pick_resume(label: str = "Resume", allow_none: str | None = None):
    """Select box for saved resumes. Returns (row, profile) or None.

    allow_none: when given, adds an extra first option with that text and returns None for it.
    """
    resumes = db.list_resumes()
    if not resumes:
        return None
    ids = [r["id"] for r in resumes]
    by_id = {r["id"]: r for r in resumes}
    options = ([0] if allow_none else []) + ids
    active = st.session_state.get("active_resume_id")
    idx = options.index(active) if active in options else 0
    rid = st.selectbox(label, options, index=idx,
                       format_func=lambda i: allow_none if i == 0 else fmt_resume(by_id[i]))
    if rid == 0:
        return None
    st.session_state["active_resume_id"] = rid
    return db.get_resume(rid)


def active_resume():
    """Currently active resume (session choice or the newest one) as (row, profile) or None."""
    resumes = db.list_resumes()
    if not resumes:
        return None
    ids = [r["id"] for r in resumes]
    rid = st.session_state.get("active_resume_id")
    if rid not in ids:
        rid = ids[0]
    return db.get_resume(rid)


def no_resume_state(extra: str = "") -> None:
    theme.empty_state("No resume yet", "Upload a PDF, paste your resume text or open a sample resume to unlock this page. " + extra)
    c1, c2, _ = st.columns([1, 1, 3])
    if c1.button("Analyze a resume", type="primary", key="nr_go"):
        go("resume")
    if c2.button("Load demo data", key="nr_demo"):
        from .. import sample_data
        res = sample_data.load_demo_data()
        flash("Demo data loaded. Everything created is labelled DEMO." if res["loaded"] else res["reason"], "success" if res["loaded"] else "info")
        st.rerun()


def demo_note(is_demo) -> None:
    if is_demo:
        theme.callout("This record is DEMO sample data, not a real person.", "demo")


def confirm_delete(label: str, key: str) -> bool:
    """Two-step confirmation: a checkbox followed by a button. Returns True when confirmed."""
    ok = st.checkbox("I understand this cannot be undone", key=f"{key}_chk")
    return st.button(label, key=f"{key}_btn", disabled=not ok)
