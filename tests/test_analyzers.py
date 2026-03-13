"""Tests for the three development opportunity analyzers."""

import pytest

from src.analyzers.affordable_housing import AffordableHousingAnalyzer
from src.analyzers.rooming import RoomingAnalyzer
from src.analyzers.subdivision import SubdivisionAnalyzer
from src.models.property import (
    DemographicInfo,
    DevelopmentType,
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


@pytest.fixture
def sample_location():
    return Location(
        latitude=-33.91,
        longitude=151.15,
        suburb="Marrickville",
        postcode="2204",
        state=State.NSW,
    )


@pytest.fixture
def good_rooming_profile(sample_location):
    return PropertyProfile(
        location=sample_location,
        lot=LotInfo(area_sqm=600, frontage_m=15),
        zoning=ZoningInfo(
            zone_code="R2",
            zone_name="Low Density Residential",
            category=ZoneCategory.RESIDENTIAL_LOW,
            permits_rooming=True,
            max_fsr=0.6,
        ),
        demographics=DemographicInfo(
            population=25000,
            vacancy_rate_pct=1.5,
            pct_renters=45,
            single_person_households_pct=30,
            rental_stress_pct=28,
        ),
        infrastructure=InfrastructureInfo(nearest_train_station_km=0.6),
        market=MarketInfo(
            median_rent_unit_weekly=500,
            median_rent_house_weekly=700,
        ),
    )


@pytest.fixture
def good_subdivision_profile(sample_location):
    return PropertyProfile(
        location=sample_location,
        lot=LotInfo(area_sqm=900, frontage_m=20, is_corner=True),
        zoning=ZoningInfo(
            zone_code="R2",
            category=ZoneCategory.RESIDENTIAL_LOW,
            permits_subdivision=True,
            min_lot_size_sqm=300,
        ),
        valuation=ValuationInfo(land_value=1_000_000, value_per_sqm=1111),
        demographics=DemographicInfo(population_growth_pct=2.5),
        market=MarketInfo(median_house_price=1_500_000, days_on_market=25),
    )


@pytest.fixture
def good_affordable_profile(sample_location):
    return PropertyProfile(
        location=sample_location,
        lot=LotInfo(area_sqm=1000),
        zoning=ZoningInfo(
            zone_code="R3",
            category=ZoneCategory.RESIDENTIAL_MEDIUM,
            permits_multi_dwelling=True,
            max_fsr=1.5,
            max_height_m=16,
        ),
        valuation=ValuationInfo(land_value=800_000, value_per_sqm=800),
        demographics=DemographicInfo(
            population=30000,
            rental_stress_pct=35,
            median_household_income=65000,
            median_rent_weekly=480,
            pct_renters=50,
            vacancy_rate_pct=1.2,
            population_growth_pct=2.2,
        ),
        infrastructure=InfrastructureInfo(
            nearest_train_station_km=0.8,
            nearest_school_km=1.0,
        ),
        market=MarketInfo(median_rent_unit_weekly=450),
    )


class TestRoomingAnalyzer:
    def test_good_site_scores_high(self, good_rooming_profile):
        analyzer = RoomingAnalyzer()
        result = analyzer.analyze(good_rooming_profile)

        assert result.development_type == DevelopmentType.ROOMING_ACCOMMODATION
        assert result.overall_score > 60
        assert result.grade in ("A", "B")
        assert len(result.score_breakdown) == 6
        assert len(result.risks) > 0
        assert len(result.recommendations) > 0

    def test_bad_zoning_scores_low(self, good_rooming_profile):
        good_rooming_profile.zoning.permits_rooming = False
        good_rooming_profile.zoning.category = ZoneCategory.INDUSTRIAL

        analyzer = RoomingAnalyzer()
        result = analyzer.analyze(good_rooming_profile)
        zoning_score = next(s for s in result.score_breakdown if s.factor == "Zoning Permissibility")
        assert zoning_score.score < 20

    def test_weights_sum_to_one(self):
        total = sum(RoomingAnalyzer.WEIGHTS.values())
        assert abs(total - 1.0) < 0.001

    def test_data_confidence_calculated(self, good_rooming_profile):
        analyzer = RoomingAnalyzer()
        result = analyzer.analyze(good_rooming_profile)
        assert 0 < result.data_confidence <= 1.0


class TestSubdivisionAnalyzer:
    def test_good_site_scores_high(self, good_subdivision_profile):
        analyzer = SubdivisionAnalyzer()
        result = analyzer.analyze(good_subdivision_profile)

        assert result.development_type == DevelopmentType.SUBDIVISION
        assert result.overall_score > 50
        assert len(result.score_breakdown) == 6

    def test_small_lot_scores_low(self, good_subdivision_profile):
        good_subdivision_profile.lot.area_sqm = 200
        good_subdivision_profile.lot.frontage_m = 8

        analyzer = SubdivisionAnalyzer()
        result = analyzer.analyze(good_subdivision_profile)
        lot_score = next(s for s in result.score_breakdown if s.factor == "Lot Geometry")
        assert lot_score.score < 30

    def test_no_subdivision_zoning(self, good_subdivision_profile):
        good_subdivision_profile.zoning.permits_subdivision = False

        analyzer = SubdivisionAnalyzer()
        result = analyzer.analyze(good_subdivision_profile)
        zoning_score = next(s for s in result.score_breakdown if s.factor == "Zoning Permissibility")
        assert zoning_score.score <= 10

    def test_weights_sum_to_one(self):
        total = sum(SubdivisionAnalyzer.WEIGHTS.values())
        assert abs(total - 1.0) < 0.001


class TestAffordableHousingAnalyzer:
    def test_good_site_scores_high(self, good_affordable_profile):
        analyzer = AffordableHousingAnalyzer()
        result = analyzer.analyze(good_affordable_profile)

        assert result.development_type == DevelopmentType.AFFORDABLE_HOUSING
        assert result.overall_score > 60
        assert len(result.score_breakdown) == 6

    def test_high_land_cost_penalised(self, good_affordable_profile):
        good_affordable_profile.valuation.value_per_sqm = 3000

        analyzer = AffordableHousingAnalyzer()
        result = analyzer.analyze(good_affordable_profile)
        land_score = next(s for s in result.score_breakdown if s.factor == "Land Cost Feasibility")
        assert land_score.score < 30

    def test_low_stress_area_scores_lower(self, good_affordable_profile):
        good_affordable_profile.demographics.rental_stress_pct = 10

        analyzer = AffordableHousingAnalyzer()
        result = analyzer.analyze(good_affordable_profile)
        stress_score = next(s for s in result.score_breakdown if s.factor == "Housing Stress Level")
        assert stress_score.score < 50

    def test_weights_sum_to_one(self):
        total = sum(AffordableHousingAnalyzer.WEIGHTS.values())
        assert abs(total - 1.0) < 0.001
