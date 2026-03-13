"""Tests for data models."""

from src.models.property import (
    DemographicInfo,
    Location,
    LotInfo,
    PropertyProfile,
    State,
    ZoneCategory,
    ZoningInfo,
)
from src.models.results import DevelopmentOpportunity, DevelopmentType, ScoreBreakdown


class TestPropertyProfile:
    def test_default_construction(self):
        loc = Location(latitude=-33.9, longitude=151.2, state=State.NSW)
        profile = PropertyProfile(location=loc)

        assert profile.lot.area_sqm == 0
        assert profile.zoning.category == ZoneCategory.UNKNOWN
        assert profile.demographics.population == 0

    def test_location_fields(self):
        loc = Location(
            latitude=-33.9,
            longitude=151.2,
            suburb="Marrickville",
            postcode="2204",
            state=State.NSW,
        )
        assert loc.suburb == "Marrickville"
        assert loc.state == State.NSW


class TestDevelopmentOpportunity:
    def test_grade_calculation(self):
        loc = Location(latitude=0, longitude=0)

        opp = DevelopmentOpportunity(
            location=loc,
            development_type=DevelopmentType.ROOMING_ACCOMMODATION,
            overall_score=85,
        )
        assert opp.grade == "A"

        opp.overall_score = 70
        assert opp.grade == "B"

        opp.overall_score = 55
        assert opp.grade == "C"

        opp.overall_score = 40
        assert opp.grade == "D"

        opp.overall_score = 20
        assert opp.grade == "F"


class TestScoreBreakdown:
    def test_weighted_score(self):
        s = ScoreBreakdown(factor="Test", score=80, weight=0.25)
        assert s.weighted_score == 20.0

    def test_zero_weight(self):
        s = ScoreBreakdown(factor="Test", score=100, weight=0.0)
        assert s.weighted_score == 0.0
