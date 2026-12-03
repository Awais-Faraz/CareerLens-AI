"""Visual theme: dark navy SaaS look plus small HTML components.

Streamlit renders Markdown with raw HTML. Component helpers therefore return
single-line HTML (no indentation) so Markdown never mistakes it for a code
block, and every piece of user text is escaped with html.escape.
"""
from __future__ import annotations

import html

import streamlit as st

COLORS = dict(bg="#0A1020", surface="#111A2E", surface2="#172138", border="#23314F", text="#E8EDF7", muted="#93A1BF",
              accent="#5B8CFF", accent2="#F2B84B", teal="#35D0BA", good="#3DD68C", warn="#F5A524", bad="#F5646E",
              violet="#A78BFA")
PALETTE = [COLORS["accent"], COLORS["teal"], COLORS["accent2"], COLORS["violet"], COLORS["good"], COLORS["bad"], "#7DD3FC", "#FB923C", "#F472B6"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--bg:#0A1020;--surface:#111A2E;--surface2:#172138;--border:#23314F;--text:#E8EDF7;--muted:#93A1BF;--accent:#5B8CFF;
--accent2:#F2B84B;--teal:#35D0BA;--good:#3DD68C;--warn:#F5A524;--bad:#F5646E;}
html,body,[class*="css"],.stApp,.stMarkdown,button,input,textarea,select{font-family:'Manrope','Segoe UI',system-ui,-apple-system,sans-serif !important;}
.stApp{background:radial-gradient(1200px 600px at 85% -10%,rgba(91,140,255,.10),transparent 60%),var(--bg);color:var(--text);}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2.2rem;padding-bottom:4rem;max-width:1240px;}
h1,h2,h3,h4{color:var(--text);letter-spacing:-.01em;font-weight:700;}
p,li,label,span{color:inherit;}
[data-testid="stSidebar"]{background:#0D1426;border-right:1px solid var(--border);}
[data-testid="stSidebar"] *{color:var(--text);}
[data-testid="stSidebarNav"] a{border-radius:10px;margin:1px 6px;padding:.15rem .4rem;}
[data-testid="stSidebarNav"] a:hover{background:rgba(91,140,255,.10);}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:rgba(91,140,255,.18);}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{border-radius:10px;border:1px solid var(--border);background:var(--surface2);color:var(--text);font-weight:600;transition:all .15s ease;}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover{border-color:var(--accent);color:#fff;background:#1C2A4A;}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{background:linear-gradient(135deg,#4F7BFF,#7A5CFF);border:0;color:#fff;box-shadow:0 6px 18px rgba(91,140,255,.28);}
.stButton>button[kind="primary"]:hover{filter:brightness(1.08);color:#fff;}
.stButton>button:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid var(--accent) !important;outline-offset:2px;}
.stTextInput input,.stTextArea textarea,.stNumberInput input,.stDateInput input,[data-baseweb="select"]>div{background:var(--surface) !important;border-color:var(--border) !important;color:var(--text) !important;border-radius:10px !important;}
.stTabs [data-baseweb="tab-list"]{gap:4px;border-bottom:1px solid var(--border);}
.stTabs [data-baseweb="tab"]{border-radius:10px 10px 0 0;padding:.5rem 1rem;color:var(--muted);font-weight:600;}
.stTabs [aria-selected="true"]{color:#fff;background:rgba(91,140,255,.12);}
[data-testid="stExpander"]{border:1px solid var(--border);border-radius:14px;background:var(--surface);}
[data-testid="stExpander"] summary{font-weight:600;}
[data-testid="stDataFrame"]{border:1px solid var(--border);border-radius:12px;overflow:hidden;}
[data-testid="stMetric"]{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:.8rem 1rem;}
[data-testid="stFileUploaderDropzone"]{background:var(--surface);border:1.5px dashed #34476e;border-radius:14px;}
.stAlert{border-radius:12px;}
hr{border-color:var(--border);}
.cl-hero{background:linear-gradient(135deg,rgba(79,123,255,.20),rgba(122,92,255,.10) 55%,rgba(53,208,186,.08));border:1px solid var(--border);border-radius:20px;padding:1.6rem 1.8rem;margin-bottom:1.2rem;}
.cl-hero h1{margin:0 0 .25rem 0;font-size:1.9rem;}
.cl-hero p{margin:0;color:var(--muted);font-size:1rem;max-width:760px;}
.cl-title{margin:0 0 1.1rem 0;}
.cl-title h1{font-size:1.75rem;margin:0;}
.cl-title p{color:var(--muted);margin:.25rem 0 0 0;}
.cl-card{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:1.1rem 1.2rem;margin-bottom:.9rem;}
.cl-card h4{margin:0 0 .5rem 0;font-size:1rem;}
.cl-card.tight{padding:.8rem 1rem;}
.cl-stat{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:1rem 1.15rem;height:100%;min-height:132px;}
.cl-stat .l{color:var(--muted);font-size:.8rem;font-weight:600;}
.cl-stat .v{font-size:1.9rem;font-weight:800;line-height:1.15;margin:.2rem 0;}
.cl-stat .h{color:var(--muted);font-size:.78rem;}
.cl-chip{display:inline-block;padding:.22rem .65rem;border-radius:999px;font-size:.78rem;font-weight:600;margin:.15rem .25rem .15rem 0;border:1px solid var(--border);background:var(--surface2);color:var(--text);}
.cl-chip.good{background:rgba(61,214,140,.12);border-color:rgba(61,214,140,.4);color:#7CE8B2;}
.cl-chip.bad{background:rgba(245,100,110,.12);border-color:rgba(245,100,110,.4);color:#FF9AA1;}
.cl-chip.warn{background:rgba(245,165,36,.12);border-color:rgba(245,165,36,.4);color:#F8C46B;}
.cl-chip.info{background:rgba(91,140,255,.14);border-color:rgba(91,140,255,.45);color:#9DB9FF;}
.cl-chip.teal{background:rgba(53,208,186,.12);border-color:rgba(53,208,186,.4);color:#7DE6D6;}
.cl-chip.demo{background:rgba(242,184,75,.14);border-color:rgba(242,184,75,.5);color:#F2B84B;}
.cl-ring{position:relative;display:inline-block;text-align:center;}
.cl-ring svg{display:block;transform:rotate(-90deg);}
.cl-ring .bgc{fill:none;stroke:#22304D;}
.cl-ring .fgc{fill:none;stroke-linecap:round;}
.cl-ring .rv{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;}
.cl-ring .rv b{font-size:1.65rem;font-weight:800;line-height:1;}
.cl-ring .rv span{font-size:.7rem;color:var(--muted);margin-top:.2rem;}
.cl-bar{margin:.5rem 0;}
.cl-bar .t{display:flex;justify-content:space-between;font-size:.82rem;color:var(--muted);margin-bottom:.25rem;}
.cl-bar .t b{color:var(--text);}
.cl-bar .r{height:8px;border-radius:99px;background:#1B2744;overflow:hidden;}
.cl-bar .f{height:100%;border-radius:99px;}
.cl-empty{text-align:center;border:1.5px dashed #34476e;border-radius:18px;padding:2.2rem 1.4rem;background:rgba(17,26,46,.6);margin:.6rem 0 1rem 0;}
.cl-empty h3{margin:.2rem 0 .3rem 0;font-size:1.15rem;}
.cl-empty p{color:var(--muted);margin:0 auto;max-width:520px;}
.cl-empty .ic{font-size:2rem;color:var(--accent);}
.cl-callout{border-radius:12px;padding:.8rem 1rem;margin:.6rem 0;border:1px solid var(--border);background:var(--surface);font-size:.9rem;}
.cl-callout.info{border-color:rgba(91,140,255,.45);background:rgba(91,140,255,.08);}
.cl-callout.warn{border-color:rgba(245,165,36,.45);background:rgba(245,165,36,.08);}
.cl-callout.good{border-color:rgba(61,214,140,.45);background:rgba(61,214,140,.08);}
.cl-callout.demo{border-color:rgba(242,184,75,.5);background:rgba(242,184,75,.08);}
.cl-row{display:flex;justify-content:space-between;gap:.8rem;padding:.5rem 0;border-bottom:1px solid #1B2744;font-size:.88rem;}
.cl-row:last-child{border-bottom:0;}
.cl-row .a{color:var(--muted);}
.cl-small{color:var(--muted);font-size:.82rem;}
@media (max-width:768px){.block-container{padding-left:1rem;padding-right:1rem;}.cl-hero{padding:1.1rem;}.cl-hero h1{font-size:1.4rem;}}
@media (prefers-reduced-motion:reduce){*{transition:none !important;}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def esc(text) -> str:
    return html.escape(str(text if text is not None else ""))


def md(html_str: str) -> None:
    st.markdown(html_str, unsafe_allow_html=True)


def score_color(value: float) -> str:
    return COLORS["good"] if value >= 75 else COLORS["accent"] if value >= 50 else COLORS["warn"] if value >= 30 else COLORS["bad"]


def page_header(title: str, subtitle: str = "") -> None:
    sub = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    md(f'<div class="cl-title"><h1>{esc(title)}</h1>{sub}</div>')


def stat_card(label: str, value, hint: str = "", color: str | None = None) -> str:
    style = f' style="color:{color}"' if color else ""
    return (f'<div class="cl-stat"><div class="l">{esc(label)}</div><div class="v"{style}>{esc(value)}</div>'
            f'<div class="h">{esc(hint)}</div></div>')


def chip(text: str, kind: str = "") -> str:
    return f'<span class="cl-chip {kind}">{esc(text)}</span>'


def chips(items, kind: str = "", empty: str = "None") -> str:
    items = list(items)
    if not items:
        return f'<span class="cl-small">{esc(empty)}</span>'
    return "".join(chip(i, kind) for i in items)


def score_ring(value: float, label: str = "", size: int = 132, stroke: float = 3.2, color: str | None = None) -> str:
    value = max(0.0, min(100.0, float(value or 0)))
    color = color or score_color(value)
    arc = ""
    if value > 0:  # a zero-length round arc would draw a stray dot
        arc = (f'<circle class="fgc" cx="18" cy="18" r="15.9155" stroke-width="{stroke}" stroke="{color}" '
               f'stroke-dasharray="{value:.1f} 100"/>')
    return (f'<div class="cl-ring" style="width:{size}px;height:{size}px">'
            f'<svg width="{size}" height="{size}" viewBox="0 0 36 36">'
            f'<circle class="bgc" cx="18" cy="18" r="15.9155" stroke-width="{stroke}"/>{arc}</svg>'
            f'<div class="rv"><b style="color:{color}">{value:.0f}</b><span>{esc(label)}</span></div></div>')


def progress_bar(pct: float, label: str = "", right: str = "", color: str | None = None) -> str:
    pct = max(0.0, min(100.0, float(pct or 0)))
    color = color or score_color(pct)
    return (f'<div class="cl-bar"><div class="t"><span>{esc(label)}</span><b>{esc(right or f"{pct:.0f}%")}</b></div>'
            f'<div class="r"><div class="f" style="width:{pct:.1f}%;background:{color}"></div></div></div>')


def card(inner: str, title: str = "", tight: bool = False) -> None:
    t = f"<h4>{esc(title)}</h4>" if title else ""
    md(f'<div class="cl-card{" tight" if tight else ""}">{t}{inner}</div>')


_EMPTY_ICON = ('<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#5B8CFF" stroke-width="1.6" stroke-linecap="round" '
               'stroke-linejoin="round"><path d="M3 13l3-8h12l3 8"/><path d="M3 13v6h18v-6h-5l-1.5 2h-5L8 13H3z"/></svg>')


def empty_state(title: str, text: str, icon: str = "") -> None:
    md(f'<div class="cl-empty"><div class="ic">{_EMPTY_ICON}</div><h3>{esc(title)}</h3><p>{esc(text)}</p></div>')


def callout(text: str, kind: str = "info") -> None:
    md(f'<div class="cl-callout {kind}">{esc(text)}</div>')


def rows(pairs) -> str:
    return "".join(f'<div class="cl-row"><span class="a">{esc(a)}</span><span>{esc(b)}</span></div>' for a, b in pairs)
