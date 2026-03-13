"""Shared UI components for PropPredict AU."""

from __future__ import annotations

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from src.models.property import (
    DemographicInfo,
    InfrastructureInfo,
    Location,
    LotInfo,
    MarketInfo,
    PropertyProfile,
    State,
    ValuationInfo,
    ZoneCategory,
    ZoningInfo,
)
from src.models.results import DevelopmentOpportunity

# ── Colour palette ──────────────────────────────────────────────────────
GRADE_COLOURS = {
    "A": "#22c55e",
    "B": "#84cc16",
    "C": "#eab308",
    "D": "#f97316",
    "F": "#ef4444",
}

DEV_TYPE_LABELS = {
    "rooming_accommodation": "Rooming Accommodation",
    "subdivision": "Block Subdivision",
    "affordable_housing": "Affordable Housing",
}

DEV_TYPE_ICONS = {
    "rooming_accommodation": "🏘️",
    "subdivision": "📐",
    "affordable_housing": "🏗️",
}

STATE_OPTIONS = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]

ZONE_CATEGORY_OPTIONS = [
    ("Unknown", "unknown"),
    ("Residential - Low Density", "residential_low"),
    ("Residential - Medium Density", "residential_medium"),
    ("Residential - High Density", "residential_high"),
    ("Mixed Use", "mixed_use"),
    ("Commercial", "commercial"),
    ("Industrial", "industrial"),
    ("Rural", "rural"),
    ("Special", "special"),
]

# ── Australian city centres for default map ─────────────────────────────
CITY_CENTRES = {
    "Sydney": (-33.8688, 151.2093),
    "Melbourne": (-37.8136, 144.9631),
    "Brisbane": (-27.4705, 153.0260),
    "Adelaide": (-34.9285, 138.6007),
    "Perth": (-31.9505, 115.8605),
    "Hobart": (-42.8821, 147.3272),
}


def location_input_form(key_prefix: str = "loc") -> Location | None:
    """Render location input form and return a Location or None."""
    st.subheader("Property Location")

    col_map, col_form = st.columns([3, 2])

    with col_form:
        with st.form(f"{key_prefix}_form"):
            state = st.selectbox("State", STATE_OPTIONS, key=f"{key_prefix}_state")

            col_lat, col_lon = st.columns(2)
            with col_lat:
                lat = st.number_input(
                    "Latitude", value=-33.8688, format="%.4f",
                    min_value=-44.0, max_value=-10.0, key=f"{key_prefix}_lat",
                )
            with col_lon:
                lon = st.number_input(
                    "Longitude", value=151.2093, format="%.4f",
                    min_value=113.0, max_value=154.0, key=f"{key_prefix}_lon",
                )

            address = st.text_input("Address (optional)", key=f"{key_prefix}_addr")
            suburb = st.text_input("Suburb", key=f"{key_prefix}_suburb")
            postcode = st.text_input("Postcode", key=f"{key_prefix}_postcode")

            submitted = st.form_submit_button("Set Location", use_container_width=True)

        if submitted:
            loc = Location(
                latitude=lat,
                longitude=lon,
                address=address,
                suburb=suburb,
                postcode=postcode,
                state=State(state),
            )
            st.session_state[f"{key_prefix}_location"] = loc

    with col_map:
        loc = st.session_state.get(f"{key_prefix}_location")
        center = (loc.latitude, loc.longitude) if loc else (-33.8688, 151.2093)

        m = folium.Map(location=center, zoom_start=14, tiles="CartoDB positron")
        if loc:
            folium.Marker(
                [loc.latitude, loc.longitude],
                popup=f"{loc.address or loc.suburb or 'Selected'}<br>{loc.state.value}",
                icon=folium.Icon(color="red", icon="home", prefix="fa"),
            ).add_to(m)

        map_data = st_folium(m, width=None, height=400, key=f"{key_prefix}_map")

        # Allow click-to-select on map
        if map_data and map_data.get("last_clicked"):
            clicked = map_data["last_clicked"]
            st.info(f"Clicked: {clicked['lat']:.4f}, {clicked['lng']:.4f} — enter in the form to use.")

    return st.session_state.get(f"{key_prefix}_location")


def property_details_form(key_prefix: str = "prop") -> dict:
    """Render optional property detail inputs. Returns a dict of overrides."""
    with st.expander("Property Details (optional — enhances accuracy)", expanded=False):
        tab_lot, tab_zone, tab_val, tab_demo, tab_infra, tab_market = st.tabs(
            ["Lot", "Zoning", "Valuation", "Demographics", "Infrastructure", "Market"]
        )

        details = {}

        with tab_lot:
            col1, col2, col3 = st.columns(3)
            with col1:
                details["lot_area"] = st.number_input(
                    "Lot area (sqm)", min_value=0.0, value=0.0,
                    step=50.0, key=f"{key_prefix}_lot_area",
                )
            with col2:
                details["frontage"] = st.number_input(
                    "Frontage (m)", min_value=0.0, value=0.0,
                    step=1.0, key=f"{key_prefix}_frontage",
                )
            with col3:
                details["is_corner"] = st.checkbox(
                    "Corner lot", key=f"{key_prefix}_corner",
                )

        with tab_zone:
            col1, col2 = st.columns(2)
            with col1:
                details["zone_code"] = st.text_input(
                    "Zone code (e.g. R2, GRZ)", key=f"{key_prefix}_zone_code",
                )
                cat_labels = [c[0] for c in ZONE_CATEGORY_OPTIONS]
                cat_values = [c[1] for c in ZONE_CATEGORY_OPTIONS]
                cat_idx = st.selectbox(
                    "Zone category", range(len(cat_labels)),
                    format_func=lambda i: cat_labels[i], key=f"{key_prefix}_zone_cat",
                )
                details["zone_category"] = cat_values[cat_idx]
            with col2:
                details["min_lot_size"] = st.number_input(
                    "Min lot size (sqm)", min_value=0.0, value=0.0,
                    step=50.0, key=f"{key_prefix}_min_lot",
                )
                details["max_fsr"] = st.number_input(
                    "Max FSR", min_value=0.0, value=0.0,
                    step=0.1, format="%.1f", key=f"{key_prefix}_fsr",
                )
                details["max_height"] = st.number_input(
                    "Max height (m)", min_value=0.0, value=0.0,
                    step=1.0, key=f"{key_prefix}_height",
                )
            col3, col4, col5 = st.columns(3)
            with col3:
                details["permits_rooming"] = st.checkbox("Permits rooming", key=f"{key_prefix}_pr")
            with col4:
                details["permits_subdivision"] = st.checkbox("Permits subdivision", key=f"{key_prefix}_ps")
            with col5:
                details["permits_multi"] = st.checkbox("Permits multi-dwelling", key=f"{key_prefix}_pm")

        with tab_val:
            col1, col2 = st.columns(2)
            with col1:
                details["land_value"] = st.number_input(
                    "Land value ($)", min_value=0, value=0,
                    step=50000, key=f"{key_prefix}_land_val",
                )
            with col2:
                details["improved_value"] = st.number_input(
                    "Improved value ($)", min_value=0, value=0,
                    step=50000, key=f"{key_prefix}_imp_val",
                )

        with tab_demo:
            col1, col2, col3 = st.columns(3)
            with col1:
                details["population"] = st.number_input("Population", min_value=0, value=0, key=f"{key_prefix}_pop")
                details["pop_growth"] = st.number_input("Population growth %", value=0.0, step=0.1, key=f"{key_prefix}_popg")
            with col2:
                details["median_income"] = st.number_input("Median household income ($)", min_value=0, value=0, step=5000, key=f"{key_prefix}_income")
                details["pct_renters"] = st.number_input("Renters %", min_value=0.0, max_value=100.0, value=0.0, key=f"{key_prefix}_renters")
            with col3:
                details["rental_stress"] = st.number_input("Rental stress %", min_value=0.0, max_value=100.0, value=0.0, key=f"{key_prefix}_stress")
                details["vacancy_rate"] = st.number_input("Vacancy rate %", min_value=0.0, max_value=50.0, value=0.0, step=0.1, key=f"{key_prefix}_vacancy")
                details["single_hh_pct"] = st.number_input("Single-person households %", min_value=0.0, max_value=100.0, value=0.0, key=f"{key_prefix}_single")

        with tab_infra:
            col1, col2 = st.columns(2)
            with col1:
                details["train_km"] = st.number_input("Nearest train (km)", min_value=0.0, value=0.0, step=0.1, key=f"{key_prefix}_train")
                details["bus_km"] = st.number_input("Nearest bus stop (km)", min_value=0.0, value=0.0, step=0.1, key=f"{key_prefix}_bus")
                details["school_km"] = st.number_input("Nearest school (km)", min_value=0.0, value=0.0, step=0.1, key=f"{key_prefix}_school")
            with col2:
                details["hospital_km"] = st.number_input("Nearest hospital (km)", min_value=0.0, value=0.0, step=0.5, key=f"{key_prefix}_hospital")
                details["shops_km"] = st.number_input("Nearest shops (km)", min_value=0.0, value=0.0, step=0.1, key=f"{key_prefix}_shops")

        with tab_market:
            col1, col2 = st.columns(2)
            with col1:
                details["median_house_price"] = st.number_input("Median house price ($)", min_value=0, value=0, step=50000, key=f"{key_prefix}_hp")
                details["median_rent_house"] = st.number_input("Median rent house ($/wk)", min_value=0.0, value=0.0, step=10.0, key=f"{key_prefix}_rh")
                details["gross_yield"] = st.number_input("Gross yield %", min_value=0.0, value=0.0, step=0.1, key=f"{key_prefix}_yield")
            with col2:
                details["median_unit_price"] = st.number_input("Median unit price ($)", min_value=0, value=0, step=50000, key=f"{key_prefix}_up")
                details["median_rent_unit"] = st.number_input("Median rent unit ($/wk)", min_value=0.0, value=0.0, step=10.0, key=f"{key_prefix}_ru")
                details["days_on_market"] = st.number_input("Days on market", min_value=0, value=0, key=f"{key_prefix}_dom")

    return details


def build_profile_from_inputs(location: Location, details: dict) -> PropertyProfile:
    """Build a PropertyProfile from the UI form inputs."""
    lot = LotInfo(
        area_sqm=details.get("lot_area", 0),
        frontage_m=details.get("frontage", 0),
        is_corner=details.get("is_corner", False),
    )

    zoning = ZoningInfo(
        zone_code=details.get("zone_code", ""),
        category=ZoneCategory(details.get("zone_category", "unknown")),
        min_lot_size_sqm=details.get("min_lot_size", 0),
        max_fsr=details.get("max_fsr", 0),
        max_height_m=details.get("max_height", 0),
        permits_rooming=details.get("permits_rooming", False),
        permits_subdivision=details.get("permits_subdivision", False),
        permits_multi_dwelling=details.get("permits_multi", False),
    )

    valuation = ValuationInfo(
        land_value=details.get("land_value", 0),
        improved_value=details.get("improved_value", 0),
    )
    if valuation.land_value > 0 and lot.area_sqm > 0:
        valuation.value_per_sqm = valuation.land_value / lot.area_sqm

    demographics = DemographicInfo(
        population=details.get("population", 0),
        population_growth_pct=details.get("pop_growth", 0),
        median_household_income=details.get("median_income", 0),
        pct_renters=details.get("pct_renters", 0),
        rental_stress_pct=details.get("rental_stress", 0),
        vacancy_rate_pct=details.get("vacancy_rate", 0),
        single_person_households_pct=details.get("single_hh_pct", 0),
        median_rent_weekly=details.get("median_rent_unit", 0),
    )

    infrastructure = InfrastructureInfo(
        nearest_train_station_km=details.get("train_km", 0),
        nearest_bus_stop_km=details.get("bus_km", 0),
        nearest_school_km=details.get("school_km", 0),
        nearest_hospital_km=details.get("hospital_km", 0),
        nearest_shopping_centre_km=details.get("shops_km", 0),
    )

    market = MarketInfo(
        median_house_price=details.get("median_house_price", 0),
        median_unit_price=details.get("median_unit_price", 0),
        median_rent_house_weekly=details.get("median_rent_house", 0),
        median_rent_unit_weekly=details.get("median_rent_unit", 0),
        gross_yield_pct=details.get("gross_yield", 0),
        days_on_market=details.get("days_on_market", 0),
    )

    return PropertyProfile(
        location=location,
        lot=lot,
        zoning=zoning,
        valuation=valuation,
        demographics=demographics,
        infrastructure=infrastructure,
        market=market,
    )


def render_score_gauge(score: float, label: str = "Overall Score") -> go.Figure:
    """Create a gauge chart for a score 0-100."""
    grade = "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D" if score >= 35 else "F"
    colour = GRADE_COLOURS[grade]

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": "/100", "font": {"size": 28}},
        title={"text": f"{label}<br><span style='font-size:1.4em; color:{colour}'>Grade {grade}</span>"},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": colour},
            "bgcolor": "#f8f9fa",
            "steps": [
                {"range": [0, 35], "color": "#fee2e2"},
                {"range": [35, 50], "color": "#fef3c7"},
                {"range": [50, 65], "color": "#fef9c3"},
                {"range": [65, 80], "color": "#ecfccb"},
                {"range": [80, 100], "color": "#dcfce7"},
            ],
        },
    ))
    fig.update_layout(height=250, margin=dict(t=80, b=20, l=30, r=30))
    return fig


def render_score_breakdown_chart(opp: DevelopmentOpportunity) -> go.Figure:
    """Create a horizontal bar chart of score breakdown."""
    factors = [s.factor for s in opp.score_breakdown]
    scores = [s.score for s in opp.score_breakdown]
    weights = [s.weight for s in opp.score_breakdown]
    weighted = [s.weighted_score for s in opp.score_breakdown]

    colours = []
    for s in scores:
        if s >= 80:
            colours.append("#22c55e")
        elif s >= 65:
            colours.append("#84cc16")
        elif s >= 50:
            colours.append("#eab308")
        elif s >= 35:
            colours.append("#f97316")
        else:
            colours.append("#ef4444")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=factors,
        x=scores,
        orientation="h",
        marker_color=colours,
        text=[f"{s:.0f} (wt {w:.0%} = {ws:.1f})" for s, w, ws in zip(scores, weights, weighted)],
        textposition="auto",
        hovertext=[s.rationale for s in opp.score_breakdown],
        hoverinfo="text",
    ))
    fig.update_layout(
        xaxis=dict(range=[0, 100], title="Score"),
        yaxis=dict(autorange="reversed"),
        height=max(250, len(factors) * 50),
        margin=dict(t=10, b=30, l=10, r=10),
    )
    return fig


def render_opportunity_card(opp: DevelopmentOpportunity) -> None:
    """Render a full opportunity result card."""
    dt_label = DEV_TYPE_LABELS.get(opp.development_type.value, opp.development_type.value)
    dt_icon = DEV_TYPE_ICONS.get(opp.development_type.value, "📊")
    grade_colour = GRADE_COLOURS.get(opp.grade, "#888")

    st.markdown(f"### {dt_icon} {dt_label}")

    # Score gauge and breakdown side by side
    col_gauge, col_bars = st.columns([1, 2])
    with col_gauge:
        st.plotly_chart(render_score_gauge(opp.overall_score), use_container_width=True)
        st.caption(f"Data confidence: {opp.data_confidence:.0%}")
    with col_bars:
        st.plotly_chart(render_score_breakdown_chart(opp), use_container_width=True)

    # Score rationales
    with st.expander("Score Details"):
        for s in opp.score_breakdown:
            st.markdown(f"**{s.factor}** — {s.score:.0f}/100 (weight {s.weight:.0%})")
            if s.rationale:
                st.caption(s.rationale)

    # Financials
    fin = opp.financials
    if fin.estimated_acquisition_cost > 0 or fin.estimated_revenue > 0:
        st.markdown("#### Financial Estimates")
        cols = st.columns(5)
        with cols[0]:
            st.metric("Acquisition", f"${fin.estimated_acquisition_cost:,.0f}" if fin.estimated_acquisition_cost else "N/A")
        with cols[1]:
            st.metric("Development", f"${fin.estimated_development_cost:,.0f}" if fin.estimated_development_cost else "N/A")
        with cols[2]:
            st.metric("Revenue/Income", f"${fin.estimated_revenue:,.0f}" if fin.estimated_revenue else "N/A")
        with cols[3]:
            st.metric("Profit/Net", f"${fin.estimated_profit:,.0f}" if fin.estimated_profit else "N/A")
        with cols[4]:
            st.metric("Est. ROI", f"{fin.estimated_roi_pct:.1f}%" if fin.estimated_roi_pct else "N/A")

        with st.expander("Assumptions"):
            for a in fin.assumptions:
                st.markdown(f"- {a}")

    # Risks
    if opp.risks:
        st.markdown("#### Risk Factors")
        for r in opp.risks:
            severity_colour = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(r.severity, "⚪")
            st.markdown(f"{severity_colour} **{r.name}** ({r.severity}) — {r.description}")

    # Recommendations
    if opp.recommendations:
        st.markdown("#### Recommendations")
        for i, rec in enumerate(opp.recommendations, 1):
            st.markdown(f"{i}. {rec}")
