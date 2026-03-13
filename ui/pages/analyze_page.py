"""Site Analysis page — analyse a single location for one development type."""

from __future__ import annotations

import streamlit as st

from src.models.property import DevelopmentType
from src.scoring.engine import ScoringEngine
from ui.components import (
    DEV_TYPE_LABELS,
    build_profile_from_inputs,
    location_input_form,
    property_details_form,
    render_opportunity_card,
)


DEV_TYPE_OPTIONS = {
    "Rooming Accommodation": DevelopmentType.ROOMING_ACCOMMODATION,
    "Block Subdivision": DevelopmentType.SUBDIVISION,
    "Affordable Housing": DevelopmentType.AFFORDABLE_HOUSING,
}


def render():
    st.title("Site Analysis")
    st.markdown("Analyse a specific location for a chosen development strategy.")

    # Development type selector
    dev_type_label = st.selectbox(
        "Development Type",
        list(DEV_TYPE_OPTIONS.keys()),
    )
    dev_type = DEV_TYPE_OPTIONS[dev_type_label]

    st.divider()

    # Location input
    location = location_input_form(key_prefix="analyze")

    # Property details
    details = property_details_form(key_prefix="analyze")

    st.divider()

    # Run analysis
    if st.button("Run Analysis", type="primary", use_container_width=True, disabled=location is None):
        if location is None:
            st.warning("Please set a location first.")
            return

        with st.spinner("Analysing property..."):
            profile = build_profile_from_inputs(location, details)
            engine = ScoringEngine()
            results = engine.analyze_profile(profile, dev_types=[dev_type])

        if results:
            st.divider()
            render_opportunity_card(results[0])
        else:
            st.error("Analysis returned no results.")

    elif location is None:
        st.info("Set a location above, optionally fill in property details, then click **Run Analysis**.")
