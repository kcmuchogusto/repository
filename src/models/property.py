"""Core data models for property analysis."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class State(str, Enum):
    NSW = "NSW"
    VIC = "VIC"
    QLD = "QLD"
    SA = "SA"
    WA = "WA"
    TAS = "TAS"
    NT = "NT"
    ACT = "ACT"


class ZoneCategory(str, Enum):
    RESIDENTIAL_LOW = "residential_low"
    RESIDENTIAL_MEDIUM = "residential_medium"
    RESIDENTIAL_HIGH = "residential_high"
    MIXED_USE = "mixed_use"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    RURAL = "rural"
    SPECIAL = "special"
    UNKNOWN = "unknown"


class DevelopmentType(str, Enum):
    ROOMING_ACCOMMODATION = "rooming_accommodation"
    SUBDIVISION = "subdivision"
    AFFORDABLE_HOUSING = "affordable_housing"


@dataclass
class Location:
    latitude: float
    longitude: float
    address: str = ""
    suburb: str = ""
    postcode: str = ""
    lga: str = ""
    state: State = State.NSW
    sa2_code: str = ""


@dataclass
class LotInfo:
    lot_number: str = ""
    plan_number: str = ""
    area_sqm: float = 0.0
    frontage_m: float = 0.0
    depth_m: float = 0.0
    is_corner: bool = False
    is_irregular: bool = False


@dataclass
class ZoningInfo:
    zone_code: str = ""
    zone_name: str = ""
    category: ZoneCategory = ZoneCategory.UNKNOWN
    min_lot_size_sqm: float = 0.0
    max_fsr: float = 0.0
    max_height_m: float = 0.0
    permits_rooming: bool = False
    permits_subdivision: bool = False
    permits_multi_dwelling: bool = False
    overlays: list[str] = field(default_factory=list)


@dataclass
class ValuationInfo:
    land_value: float = 0.0
    improved_value: float = 0.0
    valuation_year: int = 0
    value_per_sqm: float = 0.0


@dataclass
class DemographicInfo:
    population: int = 0
    population_growth_pct: float = 0.0
    median_household_income: float = 0.0
    median_rent_weekly: float = 0.0
    rental_stress_pct: float = 0.0  # % of renters paying >30% income
    vacancy_rate_pct: float = 0.0
    pct_renters: float = 0.0
    median_age: float = 0.0
    avg_household_size: float = 0.0
    single_person_households_pct: float = 0.0


@dataclass
class InfrastructureInfo:
    nearest_train_station_km: float = 0.0
    nearest_bus_stop_km: float = 0.0
    nearest_school_km: float = 0.0
    nearest_hospital_km: float = 0.0
    nearest_shopping_centre_km: float = 0.0
    walk_score: float = 0.0  # 0-100


@dataclass
class MarketInfo:
    median_house_price: float = 0.0
    median_unit_price: float = 0.0
    median_rent_house_weekly: float = 0.0
    median_rent_unit_weekly: float = 0.0
    gross_yield_pct: float = 0.0
    price_growth_1yr_pct: float = 0.0
    days_on_market: int = 0
    building_approvals_count: int = 0


@dataclass
class PropertyProfile:
    """Complete property profile aggregating all data layers."""

    location: Location
    lot: LotInfo = field(default_factory=LotInfo)
    zoning: ZoningInfo = field(default_factory=ZoningInfo)
    valuation: ValuationInfo = field(default_factory=ValuationInfo)
    demographics: DemographicInfo = field(default_factory=DemographicInfo)
    infrastructure: InfrastructureInfo = field(default_factory=InfrastructureInfo)
    market: MarketInfo = field(default_factory=MarketInfo)
