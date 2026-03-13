"""Assembles a complete PropertyProfile by querying all data sources."""

from __future__ import annotations

from src.data_sources.abs_census import ABSCensusSource
from src.data_sources.nsw_planning import NSWPlanningSource
from src.data_sources.qld_planning import QLDPlanningSource
from src.data_sources.rental_data import RentalDataSource
from src.data_sources.vic_planning import VICPlanningSource
from src.models.property import Location, PropertyProfile, State


class PropertyProfileBuilder:
    """Builds a PropertyProfile by querying relevant data sources for a location."""

    def __init__(self, cache_ttl_hours: int = 168):
        self.nsw = NSWPlanningSource(cache_ttl_hours)
        self.vic = VICPlanningSource(cache_ttl_hours)
        self.qld = QLDPlanningSource(cache_ttl_hours)
        self.abs = ABSCensusSource(cache_ttl_hours)
        self.rental = RentalDataSource(cache_ttl_hours)

    def build(self, location: Location) -> PropertyProfile:
        """Build a complete property profile for the given location."""
        profile = PropertyProfile(location=location)

        # Fetch zoning and lot data from the appropriate state source
        planning_source = self._get_planning_source(location.state)
        if planning_source:
            profile.zoning = planning_source.get_zoning_at_point(
                location.latitude, location.longitude
            )
            profile.lot = planning_source.get_lot_info_at_point(
                location.latitude, location.longitude
            )

        # Fetch demographics from ABS
        if location.sa2_code:
            profile.demographics = self.abs.get_demographics_by_sa2(location.sa2_code)

        # Fetch rental market data
        if location.postcode:
            profile.market = self.rental.get_market_info_by_postcode(
                location.postcode, location.state.value
            )

        return profile

    def _get_planning_source(self, state: State):
        return {
            State.NSW: self.nsw,
            State.VIC: self.vic,
            State.QLD: self.qld,
        }.get(state)
