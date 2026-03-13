"""Demo: Run a property analysis with sample data.

This demonstrates how the system works by creating a PropertyProfile
with realistic sample data and running all three analyzers.

Usage:
    python -m examples.demo_analysis
"""

from src.analyzers.affordable_housing import AffordableHousingAnalyzer
from src.analyzers.rooming import RoomingAnalyzer
from src.analyzers.subdivision import SubdivisionAnalyzer
from src.models.property import (
    DemographicInfo,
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
from src.scoring.report import format_comparison_report, format_opportunity_report


def create_sample_profile() -> PropertyProfile:
    """Create a realistic sample property profile for Marrickville, NSW."""
    return PropertyProfile(
        location=Location(
            latitude=-33.9110,
            longitude=151.1550,
            address="123 Illawarra Rd",
            suburb="Marrickville",
            postcode="2204",
            lga="Inner West",
            state=State.NSW,
            sa2_code="117011330",
        ),
        lot=LotInfo(
            lot_number="12",
            plan_number="DP123456",
            area_sqm=650,
            frontage_m=15,
            depth_m=43,
            is_corner=False,
        ),
        zoning=ZoningInfo(
            zone_code="R2",
            zone_name="Low Density Residential",
            category=ZoneCategory.RESIDENTIAL_LOW,
            min_lot_size_sqm=300,
            max_fsr=0.6,
            max_height_m=9.5,
            permits_rooming=True,
            permits_subdivision=True,
            permits_multi_dwelling=False,
        ),
        valuation=ValuationInfo(
            land_value=1_200_000,
            improved_value=1_600_000,
            valuation_year=2024,
            value_per_sqm=1846,
        ),
        demographics=DemographicInfo(
            population=28500,
            population_growth_pct=1.8,
            median_household_income=82000,
            median_rent_weekly=550,
            rental_stress_pct=32,
            vacancy_rate_pct=1.5,
            pct_renters=48,
            median_age=34,
            avg_household_size=2.3,
            single_person_households_pct=28,
        ),
        infrastructure=InfrastructureInfo(
            nearest_train_station_km=0.6,
            nearest_bus_stop_km=0.2,
            nearest_school_km=0.8,
            nearest_hospital_km=3.5,
            nearest_shopping_centre_km=1.2,
            walk_score=82,
        ),
        market=MarketInfo(
            median_house_price=1_750_000,
            median_unit_price=780_000,
            median_rent_house_weekly=750,
            median_rent_unit_weekly=520,
            gross_yield_pct=3.2,
            price_growth_1yr_pct=5.5,
            days_on_market=28,
            building_approvals_count=45,
        ),
    )


def main():
    profile = create_sample_profile()

    print("\n" + "=" * 70)
    print("  PropPredict AU - Demo Analysis")
    print("  Sample Property: 123 Illawarra Rd, Marrickville NSW 2204")
    print("=" * 70)

    # Run each analyzer
    rooming = RoomingAnalyzer()
    subdivision = SubdivisionAnalyzer()
    affordable = AffordableHousingAnalyzer()

    results = [
        rooming.analyze(profile),
        subdivision.analyze(profile),
        affordable.analyze(profile),
    ]
    results.sort(key=lambda r: r.overall_score, reverse=True)

    # Print comparison report
    print(format_comparison_report(results))


if __name__ == "__main__":
    main()
