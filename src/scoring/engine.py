"""Unified scoring engine that orchestrates all analyzers."""

from __future__ import annotations

from src.analyzers.affordable_housing import AffordableHousingAnalyzer
from src.analyzers.rooming import RoomingAnalyzer
from src.analyzers.subdivision import SubdivisionAnalyzer
from src.data_sources.property_profile_builder import PropertyProfileBuilder
from src.models.property import DevelopmentType, Location, PropertyProfile
from src.models.results import AreaScanResult, DevelopmentOpportunity


class ScoringEngine:
    """Orchestrates property analysis across all development types."""

    def __init__(self, cache_ttl_hours: int = 168):
        self.profile_builder = PropertyProfileBuilder(cache_ttl_hours)
        self.rooming = RoomingAnalyzer()
        self.subdivision = SubdivisionAnalyzer()
        self.affordable = AffordableHousingAnalyzer()

    def analyze_location(
        self,
        location: Location,
        dev_types: list[DevelopmentType] | None = None,
    ) -> list[DevelopmentOpportunity]:
        """Analyze a single location for development opportunities.

        Args:
            location: The property location to analyze.
            dev_types: Which development types to evaluate. If None, all three.

        Returns:
            List of DevelopmentOpportunity results, one per dev type.
        """
        if dev_types is None:
            dev_types = list(DevelopmentType)

        profile = self.profile_builder.build(location)
        return self._analyze_profile(profile, dev_types)

    def analyze_profile(
        self,
        profile: PropertyProfile,
        dev_types: list[DevelopmentType] | None = None,
    ) -> list[DevelopmentOpportunity]:
        """Analyze a pre-built property profile."""
        if dev_types is None:
            dev_types = list(DevelopmentType)
        return self._analyze_profile(profile, dev_types)

    def _analyze_profile(
        self,
        profile: PropertyProfile,
        dev_types: list[DevelopmentType],
    ) -> list[DevelopmentOpportunity]:
        results = []
        analyzers = {
            DevelopmentType.ROOMING_ACCOMMODATION: self.rooming,
            DevelopmentType.SUBDIVISION: self.subdivision,
            DevelopmentType.AFFORDABLE_HOUSING: self.affordable,
        }

        for dt in dev_types:
            analyzer = analyzers.get(dt)
            if analyzer:
                results.append(analyzer.analyze(profile))

        # Sort by overall score descending
        results.sort(key=lambda r: r.overall_score, reverse=True)
        return results

    def scan_area(
        self,
        area_name: str,
        locations: list[Location],
        dev_types: list[DevelopmentType] | None = None,
    ) -> AreaScanResult:
        """Scan multiple locations in an area and rank opportunities."""
        result = AreaScanResult(
            area_name=area_name,
            state=locations[0].state.value if locations else "",
            total_properties_scanned=len(locations),
            data_sources_used=[
                "ABS Census",
                "State Planning Portal",
                "State Rental Reports",
            ],
        )

        for loc in locations:
            opps = self.analyze_location(loc, dev_types)
            result.opportunities.extend(opps)

        # Sort all opportunities by score
        result.opportunities.sort(key=lambda o: o.overall_score, reverse=True)
        return result

    def compare_strategies(
        self, location: Location
    ) -> list[DevelopmentOpportunity]:
        """Compare all three development strategies for one location.

        Returns results sorted by overall score so the best strategy is first.
        """
        return self.analyze_location(location, dev_types=list(DevelopmentType))
