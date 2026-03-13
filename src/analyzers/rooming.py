"""Use Case 1: Rooming Accommodation Opportunity Analyzer.

Rooming accommodation (also called boarding houses) provides individual rooms
with shared facilities. This is a high-yield strategy particularly viable in
areas with strong demand from singles, students, and key workers.

Key profitability drivers:
- Per-room rent vs whole-dwelling rent arbitrage
- Low vacancy rates (strong demand from lower-income singles)
- Proximity to transport and employment centres
- Permissive zoning (NSW SEPP Housing 2021 is particularly favourable)

Data sources used:
- State planning portals (zoning permissibility)
- ABS Census (single-person households, renter %, income levels)
- State rental reports (per-room rent estimates)
- Transport data (proximity to stations/stops)
"""

from __future__ import annotations

from src.models.property import DevelopmentType, PropertyProfile
from src.models.results import (
    DevelopmentOpportunity,
    FinancialEstimate,
    RiskFactor,
    ScoreBreakdown,
)


class RoomingAnalyzer:
    """Scores and analyses rooming accommodation opportunities."""

    # Scoring weights for rooming accommodation
    WEIGHTS = {
        "zoning": 0.20,
        "demand": 0.25,
        "rental_yield": 0.20,
        "transport": 0.15,
        "lot_suitability": 0.10,
        "market_conditions": 0.10,
    }

    def analyze(self, profile: PropertyProfile) -> DevelopmentOpportunity:
        """Analyse a property profile for rooming accommodation potential."""
        scores = []
        scores.append(self._score_zoning(profile))
        scores.append(self._score_demand(profile))
        scores.append(self._score_rental_yield(profile))
        scores.append(self._score_transport(profile))
        scores.append(self._score_lot_suitability(profile))
        scores.append(self._score_market_conditions(profile))

        overall = sum(s.weighted_score for s in scores)

        opp = DevelopmentOpportunity(
            location=profile.location,
            development_type=DevelopmentType.ROOMING_ACCOMMODATION,
            overall_score=overall,
            score_breakdown=scores,
            financials=self._estimate_financials(profile),
            risks=self._identify_risks(profile),
            recommendations=self._generate_recommendations(profile, overall),
            data_confidence=self._calc_data_confidence(profile),
        )
        return opp

    def _score_zoning(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 0.0
        rationale = ""

        if p.zoning.permits_rooming:
            score = 80.0
            rationale = f"Zone {p.zoning.zone_code} permits rooming accommodation"
            # Bonus for NSW SEPP Housing 2021 which has streamlined approvals
            if p.location.state.value == "NSW" and p.zoning.category.value in (
                "residential_low", "residential_medium",
            ):
                score = 90.0
                rationale += "; NSW SEPP Housing 2021 provides streamlined pathway"
        elif p.zoning.category.value in ("residential_medium", "mixed_use"):
            score = 40.0
            rationale = "Zone may permit with DA; check local provisions"
        else:
            score = 10.0
            rationale = f"Zone {p.zoning.zone_code} unlikely to permit rooming"

        return ScoreBreakdown("Zoning Permissibility", score, self.WEIGHTS["zoning"], rationale=rationale)

    def _score_demand(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0  # baseline
        reasons = []

        d = p.demographics
        if d.single_person_households_pct > 30:
            score += 20
            reasons.append(f"High single-person households ({d.single_person_households_pct:.0f}%)")
        elif d.single_person_households_pct > 20:
            score += 10
            reasons.append(f"Moderate single-person households ({d.single_person_households_pct:.0f}%)")

        if d.pct_renters > 40:
            score += 15
            reasons.append(f"High renter population ({d.pct_renters:.0f}%)")

        if d.rental_stress_pct > 25:
            score += 10
            reasons.append(f"Rental stress evident ({d.rental_stress_pct:.0f}% in stress)")

        if d.population_growth_pct > 2:
            score += 5
            reasons.append(f"Strong population growth ({d.population_growth_pct:.1f}%)")

        score = min(score, 100)
        rationale = "; ".join(reasons) if reasons else "Insufficient demographic data"

        return ScoreBreakdown("Demand Indicators", score, self.WEIGHTS["demand"], rationale=rationale)

    def _score_rental_yield(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        m = p.market
        if m.median_rent_unit_weekly > 0:
            # Estimate per-room yield vs single dwelling
            estimated_rooms = max(3, int(p.lot.area_sqm / 100)) if p.lot.area_sqm > 0 else 4
            estimated_rooms = min(estimated_rooms, 12)
            room_rent = m.median_rent_unit_weekly * 0.70
            total_room_income = room_rent * estimated_rooms
            single_income = m.median_rent_house_weekly or m.median_rent_unit_weekly

            if single_income > 0:
                uplift = (total_room_income / single_income - 1) * 100
                if uplift > 100:
                    score = 90
                elif uplift > 50:
                    score = 75
                elif uplift > 20:
                    score = 60
                reasons.append(
                    f"~{estimated_rooms} rooms @ ${room_rent:.0f}/wk = "
                    f"${total_room_income:.0f}/wk vs ${single_income:.0f}/wk single ({uplift:.0f}% uplift)"
                )

        if m.gross_yield_pct > 0:
            if m.gross_yield_pct > 6:
                score = min(score + 10, 100)
            reasons.append(f"Area gross yield {m.gross_yield_pct:.1f}%")

        rationale = "; ".join(reasons) if reasons else "Insufficient rental data"
        return ScoreBreakdown("Rental Yield Potential", score, self.WEIGHTS["rental_yield"], rationale=rationale)

    def _score_transport(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        inf = p.infrastructure
        if inf.nearest_train_station_km > 0:
            if inf.nearest_train_station_km <= 0.8:
                score = 90
                reasons.append(f"Within 800m of train station")
            elif inf.nearest_train_station_km <= 1.5:
                score = 70
                reasons.append(f"Within 1.5km of train station")
            else:
                score = 40
                reasons.append(f"Train station {inf.nearest_train_station_km:.1f}km away")

        if inf.nearest_bus_stop_km > 0 and inf.nearest_bus_stop_km <= 0.4:
            score = min(score + 10, 100)
            reasons.append("Close to bus stop")

        rationale = "; ".join(reasons) if reasons else "No transport data available"
        return ScoreBreakdown("Transport Access", score, self.WEIGHTS["transport"], rationale=rationale)

    def _score_lot_suitability(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        lot = p.lot
        if lot.area_sqm > 0:
            if 300 <= lot.area_sqm <= 1000:
                score = 85
                reasons.append(f"Lot size {lot.area_sqm:.0f}sqm well-suited for rooming")
            elif lot.area_sqm > 1000:
                score = 70
                reasons.append(f"Large lot ({lot.area_sqm:.0f}sqm) - could accommodate many rooms")
            elif lot.area_sqm < 200:
                score = 30
                reasons.append(f"Lot too small ({lot.area_sqm:.0f}sqm) for viable rooming")
            else:
                score = 60
                reasons.append(f"Lot {lot.area_sqm:.0f}sqm is marginal for rooming")

        rationale = "; ".join(reasons) if reasons else "No lot data available"
        return ScoreBreakdown("Lot Suitability", score, self.WEIGHTS["lot_suitability"], rationale=rationale)

    def _score_market_conditions(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        d = p.demographics
        if d.vacancy_rate_pct > 0:
            if d.vacancy_rate_pct < 2:
                score = 90
                reasons.append(f"Very tight rental market ({d.vacancy_rate_pct:.1f}% vacancy)")
            elif d.vacancy_rate_pct < 3:
                score = 70
                reasons.append(f"Healthy rental demand ({d.vacancy_rate_pct:.1f}% vacancy)")
            else:
                score = 40
                reasons.append(f"Elevated vacancy ({d.vacancy_rate_pct:.1f}%)")

        rationale = "; ".join(reasons) if reasons else "No vacancy data available"
        return ScoreBreakdown("Market Conditions", score, self.WEIGHTS["market_conditions"], rationale=rationale)

    def _estimate_financials(self, p: PropertyProfile) -> FinancialEstimate:
        fin = FinancialEstimate()
        fin.assumptions = [
            "Acquisition cost based on land value + 10% transaction costs",
            "Development cost estimated at $2,500-3,500/sqm for rooming fit-out",
            "Revenue based on estimated per-room rent x occupancy rate (95%)",
            "ROI calculated as annual net income / total investment",
        ]

        if p.valuation.land_value > 0:
            fin.estimated_acquisition_cost = p.valuation.land_value * 1.10

        lot_area = p.lot.area_sqm
        if lot_area > 0:
            buildable_area = lot_area * min(p.zoning.max_fsr, 0.6) if p.zoning.max_fsr > 0 else lot_area * 0.5
            fin.estimated_development_cost = buildable_area * 3000

            rooms = max(3, int(buildable_area / 25))  # ~25sqm per room
            rooms = min(rooms, 20)

            if p.market.median_rent_unit_weekly > 0:
                room_rent = p.market.median_rent_unit_weekly * 0.70
                annual_income = room_rent * rooms * 52 * 0.95  # 95% occupancy
                fin.estimated_revenue = annual_income

                total_cost = fin.estimated_acquisition_cost + fin.estimated_development_cost
                if total_cost > 0:
                    fin.estimated_profit = annual_income - (total_cost * 0.05)  # rough opex
                    fin.estimated_roi_pct = (fin.estimated_profit / total_cost) * 100

        return fin

    def _identify_risks(self, p: PropertyProfile) -> list[RiskFactor]:
        risks = []

        if not p.zoning.permits_rooming:
            risks.append(RiskFactor(
                "Planning Risk", "high",
                "Zoning may not permit rooming accommodation; DA approval uncertain"
            ))

        if p.zoning.overlays:
            risks.append(RiskFactor(
                "Planning Overlays", "medium",
                f"Property has overlays that may restrict development: {', '.join(p.zoning.overlays)}"
            ))

        if p.demographics.vacancy_rate_pct > 4:
            risks.append(RiskFactor(
                "Vacancy Risk", "medium",
                f"Area vacancy rate ({p.demographics.vacancy_rate_pct:.1f}%) suggests weak demand"
            ))

        risks.append(RiskFactor(
            "Regulatory Risk", "medium",
            "Rooming accommodation standards (fire safety, accessibility) add compliance costs"
        ))

        return risks

    def _generate_recommendations(self, p: PropertyProfile, score: float) -> list[str]:
        recs = []
        if score >= 70:
            recs.append("Strong candidate - proceed with detailed feasibility study")
            recs.append("Engage town planner to confirm DA pathway and any site-specific constraints")
        elif score >= 50:
            recs.append("Moderate potential - investigate site-specific factors before committing")
        else:
            recs.append("Weak candidate - consider alternative development types for this site")

        if p.location.state.value == "NSW":
            recs.append("Check NSW SEPP Housing 2021 for complying development pathway (no DA needed)")

        if p.lot.area_sqm > 600:
            recs.append("Large lot may support new-build purpose-designed rooming house")
        else:
            recs.append("Consider conversion of existing dwelling to rooming accommodation")

        return recs

    def _calc_data_confidence(self, p: PropertyProfile) -> float:
        fields_present = 0
        total_fields = 6

        if p.zoning.zone_code:
            fields_present += 1
        if p.lot.area_sqm > 0:
            fields_present += 1
        if p.demographics.population > 0:
            fields_present += 1
        if p.market.median_rent_unit_weekly > 0:
            fields_present += 1
        if p.infrastructure.nearest_train_station_km > 0:
            fields_present += 1
        if p.demographics.vacancy_rate_pct > 0:
            fields_present += 1

        return fields_present / total_fields
