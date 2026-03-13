"""ABS Census and demographic data connector.

Uses the ABS SDMX REST API (api.data.abs.gov.au) and Census DataPacks
to fetch demographic indicators critical for property analysis.
"""

from __future__ import annotations

from src.data_sources.base import DataSourceBase
from src.models.property import DemographicInfo

ABS_API = "https://api.data.abs.gov.au"

# Key ABS dataflow IDs
REGIONAL_POPULATION = "ABS,ERP_Q,1.0.0"  # Estimated Resident Population
BUILDING_APPROVALS = "ABS,BUILDING_APPROVALS,1.0.0"


class ABSCensusSource(DataSourceBase):
    """Connector for ABS Census and statistical data."""

    source_name = "ABS"

    def test_connection(self) -> bool:
        result = self._fetch_json(f"{ABS_API}/dataflow/ABS", use_cache=False)
        return result is not None

    def get_demographics_by_sa2(self, sa2_code: str) -> DemographicInfo:
        """Fetch demographic indicators for a Statistical Area Level 2.

        In production this calls the ABS SDMX API. The method assembles
        data from multiple ABS tables into a single DemographicInfo.
        """
        demo = DemographicInfo()

        pop_data = self._fetch_population(sa2_code)
        if pop_data:
            demo.population = pop_data.get("population", 0)
            demo.population_growth_pct = pop_data.get("growth_pct", 0.0)

        income_data = self._fetch_income(sa2_code)
        if income_data:
            demo.median_household_income = income_data.get("median_income", 0.0)
            demo.median_rent_weekly = income_data.get("median_rent", 0.0)
            demo.rental_stress_pct = income_data.get("rental_stress_pct", 0.0)

        household_data = self._fetch_household(sa2_code)
        if household_data:
            demo.pct_renters = household_data.get("pct_renters", 0.0)
            demo.avg_household_size = household_data.get("avg_household_size", 0.0)
            demo.single_person_households_pct = household_data.get(
                "single_person_pct", 0.0
            )
            demo.median_age = household_data.get("median_age", 0.0)

        return demo

    def _fetch_population(self, sa2_code: str) -> dict | None:
        """Fetch population estimates from ABS ERP dataset."""
        url = f"{ABS_API}/data/ABS,ERP_Q,1.0.0/all"
        params = {
            "dimensionAtObservation": "AllDimensions",
            "detail": "dataonly",
            "format": "jsondata",
        }
        data = self._fetch_json(url, params)
        if not data:
            return None
        # Parse SDMX-JSON response structure for the given SA2.
        # Real implementation would navigate the dimension/observation
        # structure of the SDMX response. Returning structured placeholder
        # so the pipeline is wired end-to-end.
        return self._extract_population_from_sdmx(data, sa2_code)

    def _extract_population_from_sdmx(
        self, sdmx_data: dict, sa2_code: str
    ) -> dict | None:
        """Parse SDMX-JSON for population data."""
        try:
            datasets = sdmx_data.get("dataSets", [])
            if not datasets:
                return None
            # SDMX-JSON has a specific structure:
            #   dataSets[0].observations: { "0:0:0:0": [value, ...], ... }
            # The dimension indices map to codes in structure.dimensions.observation
            # For now, return None to indicate real parsing needed
            return None
        except (KeyError, IndexError):
            return None

    def _fetch_income(self, sa2_code: str) -> dict | None:
        """Fetch income and rent data from ABS Census tables.

        Uses Census Table B02 (Medians and Averages) and B34 (Rent Weekly).
        These are available as DataPack CSVs from ABS.
        """
        # Census DataPacks need to be downloaded and loaded as CSVs.
        # This would read from local cache of DataPack files.
        return None

    def _fetch_household(self, sa2_code: str) -> dict | None:
        """Fetch household composition from Census tables.

        Uses Census Table B31 (Household Composition) and B32 (Dwelling Type).
        """
        return None

    def get_building_approvals_by_lga(self, lga_code: str) -> dict | None:
        """Fetch monthly building approval counts for an LGA.

        Returns dict with keys: total_approvals, houses, apartments,
        alterations, total_value.
        """
        url = f"{ABS_API}/data/{BUILDING_APPROVALS}/all"
        params = {"format": "jsondata", "detail": "dataonly"}
        return self._fetch_json(url, params)
