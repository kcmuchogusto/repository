"""Area Scanner page — scan multiple locations and rank opportunities."""

from __future__ import annotations

import json

import folium
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

from src.models.property import DevelopmentType, Location, State
from src.scoring.engine import ScoringEngine
from ui.components import (
    DEV_TYPE_ICONS,
    DEV_TYPE_LABELS,
    GRADE_COLOURS,
    render_opportunity_card,
)


SAMPLE_LOCATIONS = [
    {"lat": -33.9110, "lon": 151.1550, "suburb": "Marrickville", "postcode": "2204", "state": "NSW"},
    {"lat": -33.8830, "lon": 151.2000, "suburb": "Newtown", "postcode": "2042", "state": "NSW"},
    {"lat": -33.9000, "lon": 151.1830, "suburb": "Enmore", "postcode": "2042", "state": "NSW"},
    {"lat": -37.8000, "lon": 144.8960, "suburb": "Footscray", "postcode": "3011", "state": "VIC"},
    {"lat": -27.4570, "lon": 153.0360, "suburb": "West End", "postcode": "4101", "state": "QLD"},
]


def render():
    st.title("Area Scanner")
    st.markdown("Scan multiple locations to find and rank the best development opportunities in an area.")

    # Input method
    input_method = st.radio(
        "Input method",
        ["Use sample locations", "Upload JSON file", "Enter manually"],
        horizontal=True,
    )

    locations: list[Location] = []
    area_name = ""

    if input_method == "Use sample locations":
        area_name = st.text_input("Area name", value="Inner Sydney & surrounds")
        st.caption(f"{len(SAMPLE_LOCATIONS)} sample locations: Marrickville, Newtown, Enmore, Footscray, West End")
        locations = _parse_location_list(SAMPLE_LOCATIONS)

    elif input_method == "Upload JSON file":
        area_name = st.text_input("Area name", value="Custom area")
        uploaded = st.file_uploader(
            "Upload locations JSON",
            type=["json"],
            help='JSON array of objects with keys: lat, lon, suburb, postcode, state',
        )
        if uploaded:
            try:
                data = json.loads(uploaded.read())
                locations = _parse_location_list(data)
                st.success(f"Loaded {len(locations)} locations")
            except (json.JSONDecodeError, KeyError) as e:
                st.error(f"Invalid JSON: {e}")

    elif input_method == "Enter manually":
        area_name = st.text_input("Area name", value="Custom area")
        st.markdown("Enter locations as JSON array:")
        raw = st.text_area(
            "Locations JSON",
            value=json.dumps(SAMPLE_LOCATIONS[:2], indent=2),
            height=200,
        )
        if raw:
            try:
                data = json.loads(raw)
                locations = _parse_location_list(data)
            except (json.JSONDecodeError, KeyError) as e:
                st.error(f"Invalid JSON: {e}")

    # Development type filter
    dev_filter = st.multiselect(
        "Development types to evaluate",
        ["Rooming Accommodation", "Block Subdivision", "Affordable Housing"],
        default=["Rooming Accommodation", "Block Subdivision", "Affordable Housing"],
    )

    dev_type_map = {
        "Rooming Accommodation": DevelopmentType.ROOMING_ACCOMMODATION,
        "Block Subdivision": DevelopmentType.SUBDIVISION,
        "Affordable Housing": DevelopmentType.AFFORDABLE_HOUSING,
    }
    selected_types = [dev_type_map[d] for d in dev_filter]

    top_n = st.slider("Show top N results", 5, 50, 10)

    st.divider()

    if st.button("Scan Area", type="primary", use_container_width=True, disabled=len(locations) == 0):
        if not locations:
            st.warning("No locations to scan.")
            return

        with st.spinner(f"Scanning {len(locations)} locations..."):
            engine = ScoringEngine()
            scan_result = engine.scan_area(area_name, locations, selected_types)

        st.divider()
        st.subheader(f"Results: {scan_result.area_name}")
        st.caption(f"Scanned {scan_result.total_properties_scanned} properties | "
                   f"Found {len(scan_result.opportunities)} opportunities")

        if not scan_result.opportunities:
            st.warning("No opportunities found.")
            return

        top_opps = scan_result.opportunities[:top_n]

        # ── Map of results ──────────────────────────────────────────
        _render_results_map(top_opps)

        # ── Rankings table ──────────────────────────────────────────
        st.subheader("Rankings")
        table_data = []
        for i, opp in enumerate(top_opps, 1):
            dt_icon = DEV_TYPE_ICONS.get(opp.development_type.value, "")
            table_data.append({
                "Rank": i,
                "Location": opp.location.suburb or opp.location.address or f"{opp.location.latitude:.4f}, {opp.location.longitude:.4f}",
                "Strategy": f"{dt_icon} {DEV_TYPE_LABELS.get(opp.development_type.value, '')}",
                "Score": f"{opp.overall_score:.0f}",
                "Grade": opp.grade,
                "Est. ROI": f"{opp.financials.estimated_roi_pct:.1f}%" if opp.financials.estimated_roi_pct else "N/A",
                "Confidence": f"{opp.data_confidence:.0%}",
            })
        st.dataframe(table_data, use_container_width=True, hide_index=True)

        # ── Score distribution chart ────────────────────────────────
        st.subheader("Score Distribution")
        scores_by_type = {}
        for opp in scan_result.opportunities:
            dt_label = DEV_TYPE_LABELS.get(opp.development_type.value, "")
            if dt_label not in scores_by_type:
                scores_by_type[dt_label] = []
            scores_by_type[dt_label].append(opp.overall_score)

        chart_data = []
        for dt_label, scores in scores_by_type.items():
            for s in scores:
                chart_data.append({"Strategy": dt_label, "Score": s})

        if chart_data:
            fig = px.box(
                chart_data, x="Strategy", y="Score",
                color="Strategy", points="all",
            )
            fig.update_layout(
                yaxis=dict(range=[0, 100]),
                height=350,
                showlegend=False,
                margin=dict(t=10),
            )
            st.plotly_chart(fig, use_container_width=True)

        # ── Expandable detail cards ─────────────────────────────────
        st.subheader("Detailed Results")
        for i, opp in enumerate(top_opps, 1):
            dt_label = DEV_TYPE_LABELS.get(opp.development_type.value, "")
            loc_str = opp.location.suburb or opp.location.address or "Unknown"
            with st.expander(f"#{i} — {dt_label} @ {loc_str} (Score: {opp.overall_score:.0f})"):
                render_opportunity_card(opp)

    elif len(locations) == 0:
        st.info("Add locations above, then click **Scan Area**.")


def _parse_location_list(data: list[dict]) -> list[Location]:
    locations = []
    for item in data:
        locations.append(Location(
            latitude=item["lat"],
            longitude=item["lon"],
            address=item.get("address", ""),
            suburb=item.get("suburb", ""),
            postcode=item.get("postcode", ""),
            state=State(item.get("state", "NSW")),
            sa2_code=item.get("sa2_code", ""),
        ))
    return locations


def _render_results_map(opportunities: list) -> None:
    """Render a map with markers for each opportunity."""
    if not opportunities:
        return

    # Centre on the average location
    avg_lat = sum(o.location.latitude for o in opportunities) / len(opportunities)
    avg_lon = sum(o.location.longitude for o in opportunities) / len(opportunities)

    m = folium.Map(location=[avg_lat, avg_lon], zoom_start=12, tiles="CartoDB positron")

    grade_icon_colours = {"A": "green", "B": "green", "C": "orange", "D": "orange", "F": "red"}

    for i, opp in enumerate(opportunities, 1):
        dt_label = DEV_TYPE_LABELS.get(opp.development_type.value, "")
        loc_str = opp.location.suburb or opp.location.address or ""
        colour = grade_icon_colours.get(opp.grade, "blue")

        popup_html = (
            f"<b>#{i} {dt_label}</b><br>"
            f"{loc_str}<br>"
            f"Score: {opp.overall_score:.0f}/100 (Grade {opp.grade})<br>"
            f"ROI: {opp.financials.estimated_roi_pct:.1f}%"
            if opp.financials.estimated_roi_pct
            else f"<b>#{i} {dt_label}</b><br>{loc_str}<br>Score: {opp.overall_score:.0f}/100"
        )

        folium.Marker(
            [opp.location.latitude, opp.location.longitude],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"#{i} {opp.overall_score:.0f}/100",
            icon=folium.Icon(color=colour, icon="info-sign"),
        ).add_to(m)

    st_folium(m, width=None, height=400, key="scan_results_map")
