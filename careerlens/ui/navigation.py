"""Holds the registered st.Page objects so any page can jump to another."""
from __future__ import annotations

import streamlit as st

PAGES: dict = {}


def register(pages: dict) -> None:
    PAGES.clear()
    PAGES.update(pages)


def go(key: str) -> None:
    page = PAGES.get(key)
    if page is not None:
        st.switch_page(page)
