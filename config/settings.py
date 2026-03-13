"""Configuration and data source settings."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

CACHE_DIR = Path(__file__).parent.parent / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# --- Australian Public Data Source URLs ---

ABS_API_BASE = "https://api.data.abs.gov.au"
ABS_CENSUS_DATAPACKS = "https://www.abs.gov.au/census/find-census-data/datapacks"

DATA_GOV_AU_CKAN = "https://data.gov.au/api/3"

# NSW
NSW_PLANNING_API = "https://mapprod3.environment.nsw.gov.au/arcgis/rest/services"
NSW_VALUER_GENERAL = "https://www.valuergeneral.nsw.gov.au"
NSW_TRANSPORT_API = "https://api.transport.nsw.gov.au/v1"
NSW_RENT_SALES = "https://www.facs.nsw.gov.au/resources/statistics/rent-and-sales"

# VIC
VIC_PLANNING_API = "https://mapshare.vic.gov.au/vicplan"
VIC_DATA_PORTAL = "https://www.data.vic.gov.au/api/3"
VIC_RENTAL_REPORT = "https://www.dffh.vic.gov.au/rental-report"

# QLD
QLD_PLANNING_API = "https://planning.statedevelopment.qld.gov.au"
QLD_DATA_PORTAL = "https://www.data.qld.gov.au/api/3"
QLD_RTA_RENTS = "https://www.rta.qld.gov.au/forms-resources/median-rents"


# --- Zoning mappings: state zone codes -> our categories ---

NSW_ZONE_MAP = {
    "R1": ("General Residential", "residential_medium", True, True, True),
    "R2": ("Low Density Residential", "residential_low", True, True, False),
    "R3": ("Medium Density Residential", "residential_medium", True, True, True),
    "R4": ("High Density Residential", "residential_high", True, False, True),
    "R5": ("Large Lot Residential", "residential_low", False, True, False),
    "B1": ("Neighbourhood Centre", "mixed_use", True, False, True),
    "B2": ("Local Centre", "mixed_use", True, False, True),
    "B4": ("Mixed Use", "mixed_use", True, False, True),
    "IN1": ("General Industrial", "industrial", False, False, False),
    "IN2": ("Light Industrial", "industrial", False, False, False),
    "RU1": ("Primary Production", "rural", False, True, False),
    "RU4": ("Primary Production Small Lots", "rural", False, True, False),
    "RU5": ("Village", "rural", True, True, True),
}

VIC_ZONE_MAP = {
    "GRZ": ("General Residential Zone", "residential_medium", True, True, True),
    "NRZ": ("Neighbourhood Residential Zone", "residential_low", True, True, False),
    "RGZ": ("Residential Growth Zone", "residential_high", True, True, True),
    "MUZ": ("Mixed Use Zone", "mixed_use", True, False, True),
    "C1Z": ("Commercial 1 Zone", "commercial", True, False, True),
    "C2Z": ("Commercial 2 Zone", "commercial", False, False, False),
    "IN1Z": ("Industrial 1 Zone", "industrial", False, False, False),
    "LDRZ": ("Low Density Residential Zone", "residential_low", False, True, False),
    "TZ": ("Township Zone", "residential_low", True, True, True),
}

QLD_ZONE_MAP = {
    "LDR": ("Low Density Residential", "residential_low", False, True, False),
    "MDR": ("Medium Density Residential", "residential_medium", True, True, True),
    "HDR": ("High Density Residential", "residential_high", True, False, True),
    "LMR": ("Low-Medium Density Residential", "residential_medium", True, True, True),
    "NC": ("Neighbourhood Centre", "mixed_use", True, False, True),
    "DC": ("District Centre", "mixed_use", True, False, True),
    "MU": ("Mixed Use", "mixed_use", True, False, True),
    "IN": ("Industry", "industrial", False, False, False),
    "RR": ("Rural Residential", "rural", False, True, False),
}


@dataclass
class AnalysisConfig:
    """Configuration for running an analysis."""

    states: list[str] = field(default_factory=lambda: ["NSW", "VIC", "QLD"])
    suburbs: list[str] = field(default_factory=list)
    postcodes: list[str] = field(default_factory=list)
    lgas: list[str] = field(default_factory=list)
    min_lot_size_sqm: float = 0
    max_lot_size_sqm: float = 100000
    max_price: float = 0  # 0 = no limit
    use_cache: bool = True
    cache_ttl_hours: int = 24 * 7  # 1 week
