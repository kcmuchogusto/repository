"""Use Case 3: Affordable Housing Opportunity Analyzer.

Affordable housing development targets households in housing stress
(paying >30% of income on rent). This can be profitable through:
- Government incentive programs (NHFIC, state housing funds)
- Density bonuses for affordable housing inclusion
- Community Housing Provider (CHP) partnerships
- Long-term stable income streams (government-backed tenants)

Key profitability drivers:
- Depth of housing stress in the area (demand certainty)
- Government incentive eligibility
- Zoning density allowances / bonuses for affordable housing
- Construction cost vs achievable rent gap
- Partnership opportunities with CHPs

Data sources used:
- ABS Census (income, rent stress, housing needs)
- State planning portals (zoning, density bonuses)
- State rental reports (affordable rent benchmarks)
- Government housing program eligibility criteria
"""

from __future__ import annotations

from src.models.property import DevelopmentType, PropertyProfile
from src.models.results import (
    DevelopmentOpportunity,
    FinancialEstimate,
    RiskFactor,
    ScoreBreakdown,
)


# National Rental Affordability benchmark: 75% of market rent
AFFORDABLE_RENT_DISCOUNT = 0.75

# Approximate income thresholds for affordable housing eligibility (annual)
INCOME_THRESHOLDS = {
    "very_low": 40000,   # Below 50% of area median
    "low": 60000,        # 50-80% of area median
    "moderate": 90000,   # 80-120% of area median
}


class AffordableHousingAnalyzer:
    """Scores and analyses affordable housing development opportunities."""

    WEIGHTS = {
        "housing_stress": 0.25,
        "zoning_density": 0.20,
        "incentive_eligibility": 0.15,
        "land_cost": 0.15,
        "infrastructure": 0.10,
        "demand_depth": 0.15,
    }

    def analyze(self, profile: PropertyProfile) -> DevelopmentOpportunity:
        scores = []
        scores.append(self._score_housing_stress(profile))
        scores.append(self._score_zoning_density(profile))
        scores.append(self._score_incentive_eligibility(profile))
        scores.append(self._score_land_cost(profile))
        scores.append(self._score_infrastructure(profile))
        scores.append(self._score_demand_depth(profile))

        overall = sum(s.weighted_score for s in scores)

        return DevelopmentOpportunity(
            location=profile.location,
            development_type=DevelopmentType.AFFORDABLE_HOUSING,
            overall_score=overall,
            score_breakdown=scores,
            financials=self._estimate_financials(profile),
            risks=self._identify_risks(profile),
            recommendations=self._generate_recommendations(profile, overall),
            data_confidence=self._calc_data_confidence(profile),
        )

    def _score_housing_stress(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        d = p.demographics
        if d.rental_stress_pct > 0:
            if d.rental_stress_pct > 35:
                score = 95
                reasons.append(f"Severe rental stress ({d.rental_stress_pct:.0f}% of renters in stress)")
            elif d.rental_stress_pct > 25:
                score = 80
                reasons.append(f"High rental stress ({d.rental_stress_pct:.0f}%)")
            elif d.rental_stress_pct > 15:
                score = 60
                reasons.append(f"Moderate rental stress ({d.rental_stress_pct:.0f}%)")
            else:
                score = 35
                reasons.append(f"Low rental stress ({d.rental_stress_pct:.0f}%) - weaker case for affordable housing")

        if d.median_household_income > 0 and d.median_rent_weekly > 0:
            rent_to_income = (d.median_rent_weekly * 52) / d.median_household_income * 100
            if rent_to_income > 30:
                score = min(score + 10, 100)
                reasons.append(f"Area median rent-to-income ratio {rent_to_income:.0f}% (above 30% stress threshold)")

        rationale = "; ".join(reasons) if reasons else "Insufficient rental stress data"
        return ScoreBreakdown("Housing Stress Level", score, self.WEIGHTS["housing_stress"], rationale=rationale)

    def _score_zoning_density(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        z = p.zoning
        if z.permits_multi_dwelling:
            score = 80
            reasons.append(f"Zone {z.zone_code} permits multi-dwelling development")

            if z.max_fsr > 0:
                if z.max_fsr >= 2.0:
                    score = 95
                    reasons.append(f"High FSR ({z.max_fsr}:1) allows significant density")
                elif z.max_fsr >= 1.0:
                    score = 85
                    reasons.append(f"Moderate FSR ({z.max_fsr}:1)")
                else:
                    reasons.append(f"Low FSR ({z.max_fsr}:1) limits yield")

            if z.max_height_m > 0 and z.max_height_m >= 15:
                score = min(score + 5, 100)
                reasons.append(f"Height limit ({z.max_height_m}m) supports 4+ storeys")
        else:
            score = 25
            reasons.append(f"Zone {z.zone_code} does not permit multi-dwelling housing")

        # Some councils offer density bonuses for including affordable housing
        if z.category.value in ("residential_high", "mixed_use"):
            score = min(score + 5, 100)
            reasons.append("High density / mixed use zone may offer affordable housing bonuses")

        rationale = "; ".join(reasons)
        return ScoreBreakdown("Zoning & Density", score, self.WEIGHTS["zoning_density"], rationale=rationale)

    def _score_incentive_eligibility(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        state = p.location.state.value

        # NHFIC (National Housing Finance and Investment Corporation)
        # provides low-cost finance for CHPs and affordable housing
        reasons.append("Potentially eligible for NHFIC low-cost finance (via CHP partnership)")

        # State-specific incentive programs
        if state == "NSW":
            if p.zoning.category.value in ("residential_medium", "residential_high", "mixed_use"):
                score = 75
                reasons.append("NSW SEPP Housing 2021 provides density bonuses for affordable housing")
                reasons.append("NSW has inclusionary zoning in some precincts (e.g., Ultimo-Pyrmont)")
        elif state == "VIC":
            score = 70
            reasons.append("VIC has inclusionary housing policies in growth areas")
            reasons.append("Homes Victoria provides funding for CHP-partnered projects")
        elif state == "QLD":
            score = 65
            reasons.append("QLD Housing Investment Fund supports affordable housing projects")

        # Additional points for areas likely to qualify
        d = p.demographics
        if d.median_household_income > 0 and d.median_household_income < INCOME_THRESHOLDS["moderate"]:
            score = min(score + 10, 100)
            reasons.append(f"Area median income ${d.median_household_income:,.0f} below moderate threshold")

        rationale = "; ".join(reasons)
        return ScoreBreakdown("Incentive Eligibility", score, self.WEIGHTS["incentive_eligibility"], rationale=rationale)

    def _score_land_cost(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        v = p.valuation
        if v.value_per_sqm > 0:
            # Affordable housing works better with lower land costs
            if v.value_per_sqm < 500:
                score = 90
                reasons.append(f"Low land cost (${v.value_per_sqm:.0f}/sqm) improves feasibility")
            elif v.value_per_sqm < 1000:
                score = 75
                reasons.append(f"Moderate land cost (${v.value_per_sqm:.0f}/sqm)")
            elif v.value_per_sqm < 2000:
                score = 55
                reasons.append(f"Elevated land cost (${v.value_per_sqm:.0f}/sqm) - tight feasibility")
            else:
                score = 25
                reasons.append(f"High land cost (${v.value_per_sqm:.0f}/sqm) - challenging for affordable housing")

        if v.land_value > 0 and p.lot.area_sqm > 0:
            # Check if government/discounted land is likely (e.g., surplus government sites)
            reasons.append(f"Site value ${v.land_value:,.0f} for {p.lot.area_sqm:.0f}sqm")

        rationale = "; ".join(reasons) if reasons else "No valuation data available"
        return ScoreBreakdown("Land Cost Feasibility", score, self.WEIGHTS["land_cost"], rationale=rationale)

    def _score_infrastructure(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        inf = p.infrastructure
        # Affordable housing tenants are more reliant on public transport
        if inf.nearest_train_station_km > 0:
            if inf.nearest_train_station_km <= 1.0:
                score = 90
                reasons.append("Excellent public transport access (within 1km of train)")
            elif inf.nearest_train_station_km <= 2.0:
                score = 70
                reasons.append("Good public transport access")
            else:
                score = 40
                reasons.append("Limited public transport access")

        if inf.nearest_school_km > 0 and inf.nearest_school_km <= 1.5:
            score = min(score + 10, 100)
            reasons.append("Close to school")

        if inf.nearest_hospital_km > 0 and inf.nearest_hospital_km <= 5:
            score = min(score + 5, 100)
            reasons.append("Reasonable access to health services")

        rationale = "; ".join(reasons) if reasons else "No infrastructure data available"
        return ScoreBreakdown("Infrastructure & Amenities", score, self.WEIGHTS["infrastructure"], rationale=rationale)

    def _score_demand_depth(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        d = p.demographics
        if d.population_growth_pct > 2:
            score += 15
            reasons.append(f"High population growth ({d.population_growth_pct:.1f}%) driving demand")

        if d.pct_renters > 35:
            score += 10
            reasons.append(f"Large renter population ({d.pct_renters:.0f}%)")

        if d.avg_household_size > 0 and d.avg_household_size < 2.5:
            score += 5
            reasons.append("Smaller household sizes suit apartment/unit development")

        m = p.market
        if m.building_approvals_count > 0:
            reasons.append(f"{m.building_approvals_count} recent building approvals in area")
        else:
            score += 5
            reasons.append("Low building activity suggests undersupply")

        if d.vacancy_rate_pct > 0 and d.vacancy_rate_pct < 2:
            score += 15
            reasons.append(f"Very low vacancy rate ({d.vacancy_rate_pct:.1f}%)")

        score = max(0, min(score, 100))
        rationale = "; ".join(reasons) if reasons else "Insufficient demand data"
        return ScoreBreakdown("Demand Depth", score, self.WEIGHTS["demand_depth"], rationale=rationale)

    def _estimate_financials(self, p: PropertyProfile) -> FinancialEstimate:
        fin = FinancialEstimate()
        fin.assumptions = [
            "Affordable rent set at 75% of market median (NRAS benchmark)",
            "Construction cost $3,000-4,500/sqm for multi-unit residential",
            "NHFIC finance available at ~1% below market rates (via CHP)",
            "10% of units may be market-rate to cross-subsidise affordable units",
            "Government grant/subsidy of $30,000-50,000 per affordable dwelling assumed",
        ]

        if p.valuation.land_value > 0:
            fin.estimated_acquisition_cost = p.valuation.land_value * 1.07

        lot_area = p.lot.area_sqm
        if lot_area > 0:
            fsr = p.zoning.max_fsr if p.zoning.max_fsr > 0 else 1.0
            gfa = lot_area * fsr
            unit_size_avg = 65  # sqm per affordable unit
            num_units = max(2, int(gfa * 0.85 / unit_size_avg))  # 85% efficiency

            fin.estimated_development_cost = gfa * 3800  # $/sqm build cost

            if p.market.median_rent_unit_weekly > 0:
                affordable_rent = p.market.median_rent_unit_weekly * AFFORDABLE_RENT_DISCOUNT
                annual_income = affordable_rent * num_units * 52 * 0.97  # 97% occupancy
                fin.estimated_revenue = annual_income

                # Include estimated subsidies
                subsidy = num_units * 40000
                total_cost = fin.estimated_acquisition_cost + fin.estimated_development_cost - subsidy
                net_income = annual_income * 0.70  # 30% opex allowance

                if total_cost > 0:
                    fin.estimated_profit = net_income
                    fin.estimated_roi_pct = (net_income / total_cost) * 100

                fin.assumptions.append(
                    f"Estimated {num_units} units @ {unit_size_avg}sqm, "
                    f"${affordable_rent:.0f}/wk affordable rent"
                )

        return fin

    def _identify_risks(self, p: PropertyProfile) -> list[RiskFactor]:
        risks = []

        if not p.zoning.permits_multi_dwelling:
            risks.append(RiskFactor(
                "Zoning Restriction", "high",
                "Current zoning does not permit multi-dwelling development"
            ))

        risks.append(RiskFactor(
            "Policy Risk", "medium",
            "Government incentive programs may change; verify current eligibility"
        ))

        risks.append(RiskFactor(
            "Construction Cost Risk", "medium",
            "Multi-unit construction costs are volatile; lock in builder contract early"
        ))

        if p.valuation.value_per_sqm > 1500:
            risks.append(RiskFactor(
                "Land Cost", "high",
                f"High land cost (${p.valuation.value_per_sqm:.0f}/sqm) may make affordable rents unviable"
            ))

        risks.append(RiskFactor(
            "Tenant Management", "low",
            "Partner with established CHP for tenant management and government compliance"
        ))

        return risks

    def _generate_recommendations(self, p: PropertyProfile, score: float) -> list[str]:
        recs = []

        if score >= 70:
            recs.append("Strong affordable housing candidate - engage CHP for partnership discussion")
            recs.append("Apply to NHFIC for concessional finance pre-assessment")
        elif score >= 50:
            recs.append("Moderate potential - verify government incentive eligibility before committing")
        else:
            recs.append("Weak affordable housing case - consider market-rate development instead")

        state = p.location.state.value
        if state == "NSW":
            recs.append("Investigate SEPP Housing 2021 in-fill affordable housing provisions")
            recs.append("Check if site is in an identified 'affordable housing contribution' area")
        elif state == "VIC":
            recs.append("Check if site is in a Plan Melbourne 'major activity centre' for density bonuses")
        elif state == "QLD":
            recs.append("Investigate QLD Housing Investment Fund grant eligibility")

        recs.append("Model both 100% affordable and mixed (affordable + market-rate) scenarios")

        return recs

    def _calc_data_confidence(self, p: PropertyProfile) -> float:
        fields_present = 0
        total_fields = 6

        if p.demographics.rental_stress_pct > 0:
            fields_present += 1
        if p.zoning.zone_code:
            fields_present += 1
        if p.zoning.max_fsr > 0:
            fields_present += 1
        if p.valuation.land_value > 0:
            fields_present += 1
        if p.market.median_rent_unit_weekly > 0:
            fields_present += 1
        if p.demographics.population > 0:
            fields_present += 1

        return fields_present / total_fields
