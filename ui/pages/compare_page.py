"""Strategy Comparison page — compare all three strategies for one location."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.models.property import DevelopmentType
from src.scoring.engine import ScoringEngine
from ui.components import (
    DEV_TYPE_ICONS,
    DEV_TYPE_LABELS,
    GRADE_COLOURS,
    build_profile_from_inputs,
    location_input_form,
    property_details_form,
    render_opportunity_card,
    render_score_gauge,
)


def render():
    st.title("Strategy Comparison")
    st.markdown("Compare **Rooming Accommodation**, **Block Subdivision**, and **Affordable Housing** for a single site.")

    location = location_input_form(key_prefix="compare")
    details = property_details_form(key_prefix="compare")

    st.divider()

    if st.button("Compare All Strategies", type="primary", use_container_width=True, disabled=location is None):
        if location is None:
            st.warning("Please set a location first.")
            return

        with st.spinner("Running all three analyses..."):
            profile = build_profile_from_inputs(location, details)
            engine = ScoringEngine()
            results = engine.compare_strategies(profile.location)
            # Re-run with full profile
            results = engine.analyze_profile(profile)

        if not results:
            st.error("No results returned.")
            return

        st.divider()

        # ── Summary row ─────────────────────────────────────────────
        st.subheader("Summary")
        cols = st.columns(len(results))
        for i, opp in enumerate(results):
            dt_label = DEV_TYPE_LABELS.get(opp.development_type.value, "")
            dt_icon = DEV_TYPE_ICONS.get(opp.development_type.value, "")
            with cols[i]:
                st.plotly_chart(
                    render_score_gauge(opp.overall_score, f"{dt_icon} {dt_label}"),
                    use_container_width=True,
                )
                roi = opp.financials.estimated_roi_pct
                st.metric("Est. ROI", f"{roi:.1f}%" if roi else "N/A")

        # ── Radar chart comparing all strategies ────────────────────
        st.subheader("Factor Comparison")
        _render_radar(results)

        # ── Best strategy callout ───────────────────────────────────
        best = results[0]
        best_label = DEV_TYPE_LABELS.get(best.development_type.value, "")
        best_icon = DEV_TYPE_ICONS.get(best.development_type.value, "")
        st.success(f"**Best Strategy: {best_icon} {best_label}** — Score {best.overall_score:.0f}/100 (Grade {best.grade})")

        # ── Detailed cards ──────────────────────────────────────────
        st.divider()
        for opp in results:
            with st.container():
                render_opportunity_card(opp)
                st.divider()

    elif location is None:
        st.info("Set a location above, then click **Compare All Strategies**.")


def _render_radar(results: list) -> None:
    """Render a radar chart overlaying score factors for all strategies."""
    fig = go.Figure()

    colours = ["#3b82f6", "#22c55e", "#f59e0b"]

    for i, opp in enumerate(results):
        dt_label = DEV_TYPE_LABELS.get(opp.development_type.value, "")
        factors = [s.factor for s in opp.score_breakdown]
        scores = [s.score for s in opp.score_breakdown]
        # Close the radar
        factors_closed = factors + [factors[0]]
        scores_closed = scores + [scores[0]]

        fig.add_trace(go.Scatterpolar(
            r=scores_closed,
            theta=factors_closed,
            name=dt_label,
            line=dict(color=colours[i % len(colours)]),
            fill="toself",
            opacity=0.3,
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        height=450,
        margin=dict(t=30, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.15),
    )
    st.plotly_chart(fig, use_container_width=True)
