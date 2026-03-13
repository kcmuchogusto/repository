"""Data Sources page — shows available data sources and status."""

from __future__ import annotations

import streamlit as st


DATA_SOURCES = [
    {
        "name": "ABS Census / Statistics",
        "url": "https://api.data.abs.gov.au",
        "description": "Population, demographics, income, rent stress, household composition, building approvals.",
        "datasets": ["ERP (Population)", "Census DataPacks", "Building Approvals (8731.0)"],
        "format": "SDMX-JSON API, CSV DataPacks",
        "use_cases": ["Rooming", "Subdivision", "Affordable Housing"],
    },
    {
        "name": "NSW Planning Portal",
        "url": "https://mapprod3.environment.nsw.gov.au/arcgis/rest/services",
        "description": "Zoning maps (LEP), FSR, height limits, minimum lot sizes, heritage overlays for all of NSW.",
        "datasets": ["Land Zoning", "Floor Space Ratio", "Height of Buildings", "Lot Size"],
        "format": "ArcGIS REST API (JSON, GeoJSON)",
        "use_cases": ["Rooming", "Subdivision", "Affordable Housing"],
    },
    {
        "name": "VicPlan (Victoria)",
        "url": "https://mapshare.vic.gov.au/vicplan",
        "description": "Victorian planning zones, overlays, parcel boundaries, and scheme ordinance.",
        "datasets": ["Planning Scheme Zones", "Parcel/Lot Boundaries", "Overlays"],
        "format": "WFS (GeoJSON)",
        "use_cases": ["Rooming", "Subdivision", "Affordable Housing"],
    },
    {
        "name": "QLD Spatial Services",
        "url": "https://spatial-gis.information.qld.gov.au",
        "description": "Queensland lot/parcel data, planning scheme zones, and property valuations.",
        "datasets": ["Lot/Plan Cadastre", "Planning Scheme Zones", "Property Valuations"],
        "format": "WFS / ArcGIS REST (GeoJSON)",
        "use_cases": ["Rooming", "Subdivision", "Affordable Housing"],
    },
    {
        "name": "NSW Rent & Sales Report",
        "url": "https://www.facs.nsw.gov.au/resources/statistics/rent-and-sales",
        "description": "Quarterly median rents by LGA, postcode, dwelling type, and bedrooms across NSW.",
        "datasets": ["Median Rents by Postcode", "Median Rents by LGA"],
        "format": "CSV, PDF",
        "use_cases": ["Rooming", "Affordable Housing"],
    },
    {
        "name": "VIC Rental Report (DFFH)",
        "url": "https://www.dffh.vic.gov.au/rental-report",
        "description": "Quarterly median rents by LGA and bedrooms for Victoria.",
        "datasets": ["Median Rents by LGA"],
        "format": "CSV, PDF",
        "use_cases": ["Rooming", "Affordable Housing"],
    },
    {
        "name": "QLD RTA Median Rents",
        "url": "https://www.rta.qld.gov.au/forms-resources/median-rents",
        "description": "Quarterly median rents including rooming accommodation as a category.",
        "datasets": ["Median Rents by LGA", "Rooming Accommodation Rents"],
        "format": "CSV, Interactive Dashboard",
        "use_cases": ["Rooming", "Affordable Housing"],
    },
    {
        "name": "NSW Valuer General",
        "url": "https://www.valuergeneral.nsw.gov.au/land_values",
        "description": "Annual land valuations for every property in NSW.",
        "datasets": ["Land Values by Property"],
        "format": "CSV Bulk Download",
        "use_cases": ["Subdivision", "Affordable Housing"],
    },
    {
        "name": "G-NAF (National Address File)",
        "url": "https://data.gov.au/dataset/ds-dga-19432f89-dc3a-4ef3-b943-5326ef1dbecc",
        "description": "~15 million geocoded Australian addresses. Foundation for linking datasets.",
        "datasets": ["Address Geocodes"],
        "format": "PSV (Pipe-Separated Values)",
        "use_cases": ["All — address linkage"],
    },
    {
        "name": "NSW Transport Open Data",
        "url": "https://opendata.transport.nsw.gov.au",
        "description": "Public transport routes, stops, and timetables (GTFS format).",
        "datasets": ["Train Stations", "Bus Stops", "Ferry Wharves"],
        "format": "GTFS, API",
        "use_cases": ["Rooming", "Affordable Housing"],
    },
]


def render():
    st.title("Data Sources")
    st.markdown(
        "PropPredict AU uses **publicly available Australian government data**. "
        "Below are the data sources integrated into the analysis pipeline."
    )

    # Summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Data Sources", len(DATA_SOURCES))
    with col2:
        total_datasets = sum(len(d["datasets"]) for d in DATA_SOURCES)
        st.metric("Datasets", total_datasets)
    with col3:
        states = set()
        for d in DATA_SOURCES:
            name = d["name"]
            if "NSW" in name:
                states.add("NSW")
            elif "VIC" in name or "Vic" in name:
                states.add("VIC")
            elif "QLD" in name:
                states.add("QLD")
            else:
                states.update(["NSW", "VIC", "QLD"])
        st.metric("States Covered", f"{len(states)}+")

    st.divider()

    # Filter by use case
    use_case_filter = st.multiselect(
        "Filter by use case",
        ["Rooming", "Subdivision", "Affordable Housing", "All — address linkage"],
        default=[],
    )

    for source in DATA_SOURCES:
        # Apply filter
        if use_case_filter:
            if not any(uc in source["use_cases"] for uc in use_case_filter):
                continue

        with st.container(border=True):
            col_info, col_meta = st.columns([3, 1])

            with col_info:
                st.markdown(f"#### {source['name']}")
                st.markdown(source["description"])
                st.caption(f"**Datasets:** {', '.join(source['datasets'])}")

            with col_meta:
                st.markdown(f"**Format:** {source['format']}")
                use_case_tags = " ".join(
                    f"`{uc}`" for uc in source["use_cases"]
                )
                st.markdown(f"**Use cases:** {use_case_tags}")
                st.markdown(f"[Open source]({source['url']})")

    st.divider()
    st.markdown("### How to load data")
    st.markdown("""
1. **ABS Census DataPacks** — Download CSV packs from [ABS](https://www.abs.gov.au/census/find-census-data/datapacks) and place in `data/cache/`
2. **State Rental Reports** — Download quarterly CSVs from the state links above and place in `data/cache/`
3. **Planning/Zoning data** — Queried live via API (no download needed)
4. **Land Valuations** — Download from state Valuer General sites and place in `data/cache/`

The app will automatically query live APIs where available and fall back to cached local data.
    """)
