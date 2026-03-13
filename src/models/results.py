"""Result models for development analysis."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.models.property import DevelopmentType, Location


@dataclass
class ScoreBreakdown:
    """Individual scoring component with weight and rationale."""

    factor: str
    score: float  # 0-100
    weight: float  # 0-1, weights sum to 1
    weighted_score: float = 0.0
    rationale: str = ""

    def __post_init__(self):
        self.weighted_score = self.score * self.weight


@dataclass
class FinancialEstimate:
    estimated_acquisition_cost: float = 0.0
    estimated_development_cost: float = 0.0
    estimated_revenue: float = 0.0
    estimated_profit: float = 0.0
    estimated_roi_pct: float = 0.0
    assumptions: list[str] = field(default_factory=list)


@dataclass
class RiskFactor:
    name: str
    severity: str  # low, medium, high
    description: str


@dataclass
class DevelopmentOpportunity:
    """A scored and analysed development opportunity."""

    location: Location
    development_type: DevelopmentType
    overall_score: float = 0.0  # 0-100
    score_breakdown: list[ScoreBreakdown] = field(default_factory=list)
    financials: FinancialEstimate = field(default_factory=FinancialEstimate)
    risks: list[RiskFactor] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    data_confidence: float = 0.0  # 0-1, how complete the input data was

    @property
    def grade(self) -> str:
        if self.overall_score >= 80:
            return "A"
        if self.overall_score >= 65:
            return "B"
        if self.overall_score >= 50:
            return "C"
        if self.overall_score >= 35:
            return "D"
        return "F"


@dataclass
class AreaScanResult:
    """Results from scanning an area for opportunities."""

    area_name: str
    state: str
    opportunities: list[DevelopmentOpportunity] = field(default_factory=list)
    total_properties_scanned: int = 0
    data_sources_used: list[str] = field(default_factory=list)
