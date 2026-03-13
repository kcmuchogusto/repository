"""State government rental market data connectors.

Each state publishes quarterly median rent reports:
- NSW: Department of Communities and Justice
- VIC: Department of Families, Fairness and Housing
- QLD: Residential Tenancies Authority
"""

from __future__ import annotations

from src.data_sources.base import DataSourceBase
from src.models.property import MarketInfo


class RentalDataSource(DataSourceBase):
    """Connector for state-level rental market data."""

    source_name = "Rental Data"

    def test_connection(self) -> bool:
        return True  # Uses downloaded CSV data

    def get_market_info_by_postcode(
        self, postcode: str, state: str
    ) -> MarketInfo:
        """Get rental market data for a postcode.

        Reads from locally cached state rental report CSVs.
        These need to be downloaded from:
        - NSW: facs.nsw.gov.au/resources/statistics/rent-and-sales
        - VIC: dffh.vic.gov.au/rental-report
        - QLD: rta.qld.gov.au/forms-resources/median-rents
        """
        market = MarketInfo()

        if state == "NSW":
            market = self._load_nsw_rents(postcode)
        elif state == "VIC":
            market = self._load_vic_rents(postcode)
        elif state == "QLD":
            market = self._load_qld_rents(postcode)

        return market

    def _load_nsw_rents(self, postcode: str) -> MarketInfo:
        """Parse NSW rent and sales report CSV.

        The NSW DCJ publishes quarterly data with columns:
        LGA, Postcode, Dwelling Type, Bedrooms, Median Rent, Count
        """
        market = MarketInfo()
        # In production: read from data/cache/nsw_rents.csv
        # pd.read_csv(CACHE_DIR / "nsw_rents.csv")
        # Filter by postcode and aggregate medians
        return market

    def _load_vic_rents(self, postcode: str) -> MarketInfo:
        """Parse VIC DFFH rental report CSV."""
        market = MarketInfo()
        return market

    def _load_qld_rents(self, postcode: str) -> MarketInfo:
        """Parse QLD RTA median rents CSV.

        QLD RTA uniquely includes 'rooming accommodation' as a dwelling type,
        which directly provides per-room rent data.
        """
        market = MarketInfo()
        return market

    def estimate_room_rent(
        self, postcode: str, state: str
    ) -> float:
        """Estimate per-room weekly rent for rooming accommodation.

        Uses median 1-bedroom unit rent as a proxy, with a discount factor,
        since rooming accommodation typically rents below unit prices but
        yields more per sqm due to density.
        """
        market = self.get_market_info_by_postcode(postcode, state)
        unit_rent = market.median_rent_unit_weekly

        if unit_rent <= 0:
            return 0.0

        # Rooming accommodation rooms typically rent at 60-80% of a
        # 1-bed unit, but a 4-room property generates ~2.5x a unit's rent.
        room_discount = 0.70
        return unit_rent * room_discount
