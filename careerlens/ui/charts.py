"""Plotly chart builders (dark theme)."""
from __future__ import annotations

import plotly.graph_objects as go

from ..skills_data import CATEGORY_ORDER
from .theme import COLORS, PALETTE

_FONT = dict(family="Manrope, Segoe UI, sans-serif", color=COLORS["text"])


def _base(fig: go.Figure, height: int = 320, legend: bool = True) -> go.Figure:
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=_FONT,
                      margin=dict(l=10, r=10, t=30, b=10), showlegend=legend,
                      legend=dict(orientation="h", y=-0.15, font=dict(size=11)))
    fig.update_xaxes(gridcolor="#1B2744", zerolinecolor="#1B2744")
    fig.update_yaxes(gridcolor="#1B2744", zerolinecolor="#1B2744")
    return fig


def category_donut(skills: dict) -> go.Figure:
    counts: dict[str, int] = {}
    for info in skills.values():
        counts[info["category"]] = counts.get(info["category"], 0) + 1
    labels = [c for c in CATEGORY_ORDER if c in counts] + [c for c in counts if c not in CATEGORY_ORDER]
    fig = go.Figure(go.Pie(labels=labels, values=[counts[c] for c in labels], hole=0.62, marker=dict(colors=PALETTE, line=dict(color="#0A1020", width=2)),
                           textinfo="value", hovertemplate="%{label}: %{value} skills<extra></extra>"))
    return _base(fig, 300)


def top_skills_bar(skills: dict, n: int = 10) -> go.Figure:
    top = sorted(skills.items(), key=lambda kv: (-kv[1]["mentions"], kv[0]))[:n][::-1]
    fig = go.Figure(go.Bar(x=[i["mentions"] for _, i in top], y=[s for s, _ in top], orientation="h", marker_color=COLORS["accent"],
                           hovertemplate="%{y}: %{x} mentions<extra></extra>"))
    fig.update_xaxes(title="Mentions in resume", dtick=1)
    return _base(fig, 320, False)


def gauge(value: float, title: str = "") -> go.Figure:
    fig = go.Figure(go.Indicator(mode="gauge+number", value=value, number=dict(suffix="%", font=dict(size=36)),
                                 title=dict(text=title, font=dict(size=13, color=COLORS["muted"])),
                                 gauge=dict(axis=dict(range=[0, 100], tickcolor="#475A85"), bar=dict(color=COLORS["accent"]),
                                            bgcolor="#1B2744", borderwidth=0,
                                            steps=[dict(range=[0, 40], color="rgba(245,100,110,.15)"), dict(range=[40, 70], color="rgba(245,165,36,.15)"),
                                                   dict(range=[70, 100], color="rgba(61,214,140,.15)")])))
    return _base(fig, 230, False)


def match_breakdown(breakdown: list[dict]) -> go.Figure:
    rows = [b for b in breakdown if b["weight"] > 0]
    fig = go.Figure()
    fig.add_bar(name="Component score", y=[r["component"] for r in rows][::-1], x=[r["score"] for r in rows][::-1], orientation="h",
                marker_color=COLORS["accent"], text=[f'{r["score"]:.0f}%' for r in rows][::-1], textposition="auto")
    fig.update_xaxes(range=[0, 100], title="Score (%)")
    return _base(fig, 280, False)


def radar(labels: list[str], have: list[float], target: list[float] | None = None) -> go.Figure:
    fig = go.Figure()
    if target is not None:
        fig.add_trace(go.Scatterpolar(r=target + target[:1], theta=labels + labels[:1], name="Target", line=dict(color=COLORS["accent2"], dash="dot")))
    fig.add_trace(go.Scatterpolar(r=have + have[:1], theta=labels + labels[:1], name="You", fill="toself", line=dict(color=COLORS["accent"]),
                                  fillcolor="rgba(91,140,255,.25)"))
    fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[0, 100], gridcolor="#1B2744", tickfont=dict(size=9)),
                                 angularaxis=dict(gridcolor="#1B2744")))
    return _base(fig, 340)


def gap_priority_bar(counts: dict[str, tuple[int, int]]) -> go.Figure:
    """counts: priority -> (have, missing)."""
    prios = list(counts)
    fig = go.Figure()
    fig.add_bar(name="Have", x=prios, y=[counts[p][0] for p in prios], marker_color=COLORS["good"])
    fig.add_bar(name="Missing", x=prios, y=[counts[p][1] for p in prios], marker_color=COLORS["bad"])
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Skills", dtick=1)
    return _base(fig, 300)


def hours_bar(items: list[tuple[str, int, str]]) -> go.Figure:
    colors = {"High": COLORS["bad"], "Medium": COLORS["warn"], "Low": COLORS["teal"]}
    items = items[:15][::-1]
    fig = go.Figure(go.Bar(x=[h for _, h, _ in items], y=[s for s, _, _ in items], orientation="h",
                           marker_color=[colors.get(p, COLORS["accent"]) for _, _, p in items],
                           hovertemplate="%{y}: %{x} h<extra></extra>"))
    fig.update_xaxes(title="Estimated study hours")
    return _base(fig, max(260, 26 * len(items) + 80), False)


def phase_progress(names: list[str], pct: list[float]) -> go.Figure:
    fig = go.Figure(go.Bar(x=pct[::-1], y=names[::-1], orientation="h", marker_color=[COLORS["good"] if p >= 100 else COLORS["accent"] for p in pct[::-1]],
                           text=[f"{p:.0f}%" for p in pct[::-1]], textposition="auto"))
    fig.update_xaxes(range=[0, 100], title="Completed (%)")
    return _base(fig, 300, False)


def status_donut(counts: dict[str, int]) -> go.Figure:
    labels = [k for k, v in counts.items() if v]
    cmap = {"Interested": COLORS["accent"], "Preparing": COLORS["violet"], "Applied": COLORS["teal"],
            "Interview": COLORS["accent2"], "Rejected": COLORS["bad"], "Offer": COLORS["good"]}
    fig = go.Figure(go.Pie(labels=labels, values=[counts[k] for k in labels], hole=0.6,
                           marker=dict(colors=[cmap.get(k, COLORS["accent"]) for k in labels], line=dict(color="#0A1020", width=2))))
    return _base(fig, 300)


def timeline_bar(dates: list[str], counts: list[int]) -> go.Figure:
    fig = go.Figure(go.Bar(x=dates, y=counts, marker_color=COLORS["teal"]))
    fig.update_yaxes(title="Applications", dtick=1)
    fig.update_xaxes(type="category", title="Date applied")  # dates are labels, not a continuous time axis
    fig.update_traces(width=0.35)
    return _base(fig, 280, False)


def scores_by_group(groups: list[str], scores: list[float]) -> go.Figure:
    fig = go.Figure(go.Bar(x=groups, y=scores, marker_color=[COLORS["good"] if s >= 75 else COLORS["accent"] if s >= 50 else COLORS["bad"] for s in scores],
                           text=[f"{s:.0f}%" for s in scores], textposition="auto"))
    fig.update_yaxes(range=[0, 100], title="Average score (%)")
    return _base(fig, 300, False)


def score_trend(scores: list[float]) -> go.Figure:
    fig = go.Figure(go.Scatter(x=list(range(1, len(scores) + 1)), y=scores, mode="lines+markers", line=dict(color=COLORS["accent"]), marker=dict(size=7)))
    fig.update_xaxes(title="Answer number", dtick=1)
    fig.update_yaxes(range=[0, 100], title="Score (%)")
    return _base(fig, 280, False)


def job_scores_bar(titles: list[str], scores: list[float]) -> go.Figure:
    order = list(range(len(titles)))[::-1]
    fig = go.Figure(go.Bar(x=[scores[i] for i in order], y=[titles[i] for i in order], orientation="h",
                           marker_color=[COLORS["good"] if scores[i] >= 75 else COLORS["accent"] if scores[i] >= 50 else COLORS["warn"] if scores[i] >= 30 else COLORS["bad"] for i in order],
                           text=[f"{scores[i]:.0f}%" for i in order], textposition="auto"))
    fig.update_xaxes(range=[0, 100], title="Overall match (%)")
    return _base(fig, max(260, 34 * len(titles) + 80), False)
