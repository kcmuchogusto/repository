"""Use Case 2: Block Subdivision Opportunity Analyzer.

Subdivision involves splitting a single lot into two or more smaller lots
for separate sale or development. Profitability depends on the spread between
the original lot value and the sum of the subdivided lot values.

Key profitability drivers:
- Lot size relative to minimum lot size requirements
- Lot dimensions (frontage, depth) allowing practical subdivision
- Price differential (value of 2+ lots > value of 1 original lot)
- Market demand for smaller lots in the area
- Infrastructure availability (each new lot needs services)

Data sources used:
- State planning portals (minimum lot sizes, zoning)
- State cadastral data (current lot dimensions)
- Land valuations (value per sqm benchmarking)
- ABS data (population growth, building approvals)
"""

from __future__ import annotations

from src.models.property import DevelopmentType, PropertyProfile
from src.models.results import (
    DevelopmentOpportunity,
    FinancialEstimate,
    RiskFactor,
    ScoreBreakdown,
)


class SubdivisionAnalyzer:
    """Scores and analyses subdivision opportunities."""

    WEIGHTS = {
        "zoning": 0.20,
        "lot_geometry": 0.25,
        "value_uplift": 0.20,
        "market_demand": 0.15,
        "infrastructure": 0.10,
        "planning_risk": 0.10,
    }

    def analyze(self, profile: PropertyProfile) -> DevelopmentOpportunity:
        scores = []
        scores.append(self._score_zoning(profile))
        scores.append(self._score_lot_geometry(profile))
        scores.append(self._score_value_uplift(profile))
        scores.append(self._score_market_demand(profile))
        scores.append(self._score_infrastructure(profile))
        scores.append(self._score_planning_risk(profile))

        overall = sum(s.weighted_score for s in scores)

        return DevelopmentOpportunity(
            location=profile.location,
            development_type=DevelopmentType.SUBDIVISION,
            overall_score=overall,
            score_breakdown=scores,
            financials=self._estimate_financials(profile),
            risks=self._identify_risks(profile),
            recommendations=self._generate_recommendations(profile, overall),
            data_confidence=self._calc_data_confidence(profile),
        )

    def _score_zoning(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 0.0
        rationale = ""

        if not p.zoning.permits_subdivision:
            score = 10.0
            rationale = f"Zone {p.zoning.zone_code} does not readily permit subdivision"
            return ScoreBreakdown("Zoning Permissibility", score, self.WEIGHTS["zoning"], rationale=rationale)

        if p.zoning.min_lot_size_sqm > 0 and p.lot.area_sqm > 0:
            potential_lots = int(p.lot.area_sqm / p.zoning.min_lot_size_sqm)
            if potential_lots >= 3:
                score = 95.0
                rationale = f"Lot can yield ~{potential_lots} lots (min lot size {p.zoning.min_lot_size_sqm:.0f}sqm)"
            elif potential_lots >= 2:
                score = 80.0
                rationale = f"Lot can be split into 2 lots (min lot size {p.zoning.min_lot_size_sqm:.0f}sqm)"
            else:
                score = 30.0
                rationale = f"Lot too small to meet minimum lot size of {p.zoning.min_lot_size_sqm:.0f}sqm"
        else:
            score = 60.0
            rationale = "Subdivision permitted but minimum lot size data unavailable"

        return ScoreBreakdown("Zoning Permissibility", score, self.WEIGHTS["zoning"], rationale=rationale)

    def _score_lot_geometry(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []
        lot = p.lot

        if lot.area_sqm > 0:
            if lot.area_sqm >= 1000:
                score = 90
                reasons.append(f"Large lot ({lot.area_sqm:.0f}sqm) offers multiple subdivision options")
            elif lot.area_sqm >= 600:
                score = 75
                reasons.append(f"Lot {lot.area_sqm:.0f}sqm suitable for dual occupancy subdivision")
            elif lot.area_sqm >= 450:
                score = 55
                reasons.append(f"Lot {lot.area_sqm:.0f}sqm marginal for subdivision")
            else:
                score = 20
                reasons.append(f"Lot {lot.area_sqm:.0f}sqm too small for practical subdivision")

        if lot.frontage_m > 0:
            if lot.frontage_m >= 20:
                score = min(score + 10, 100)
                reasons.append(f"Good frontage ({lot.frontage_m:.0f}m) allows battle-axe or side-by-side")
            elif lot.frontage_m >= 15:
                reasons.append(f"Adequate frontage ({lot.frontage_m:.0f}m)")
            else:
                score = max(score - 15, 0)
                reasons.append(f"Narrow frontage ({lot.frontage_m:.0f}m) limits subdivision options")

        if lot.is_corner:
            score = min(score + 10, 100)
            reasons.append("Corner lot allows dual street access for subdivided lots")

        rationale = "; ".join(reasons) if reasons else "No lot geometry data available"
        return ScoreBreakdown("Lot Geometry", score, self.WEIGHTS["lot_geometry"], rationale=rationale)

    def _score_value_uplift(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        v = p.valuation
        m = p.market
        z = p.zoning

        if v.land_value > 0 and z.min_lot_size_sqm > 0 and p.lot.area_sqm > 0:
            potential_lots = int(p.lot.area_sqm / z.min_lot_size_sqm)
            if potential_lots >= 2:
                # If median house price is known, estimate subdivided value
                if m.median_house_price > 0:
                    # Each new lot sells at ~60-80% of median (smaller lot discount)
                    new_lot_value = m.median_house_price * 0.65
                    total_new_value = new_lot_value * potential_lots
                    uplift = ((total_new_value / v.land_value) - 1) * 100

                    if uplift > 100:
                        score = 95
                    elif uplift > 50:
                        score = 80
                    elif uplift > 20:
                        score = 65
                    elif uplift > 0:
                        score = 50
                    else:
                        score = 25
                    reasons.append(
                        f"Estimated {potential_lots} lots @ ${new_lot_value:,.0f} = "
                        f"${total_new_value:,.0f} vs ${v.land_value:,.0f} current ({uplift:.0f}% uplift)"
                    )

        if v.value_per_sqm > 0 and m.median_house_price > 0:
            area_avg_per_sqm = m.median_house_price / 500  # rough avg lot size
            if v.value_per_sqm < area_avg_per_sqm * 0.7:
                score = min(score + 10, 100)
                reasons.append("Land value per sqm below area average - potential upside")

        rationale = "; ".join(reasons) if reasons else "Insufficient valuation data for uplift estimate"
        return ScoreBreakdown("Value Uplift Potential", score, self.WEIGHTS["value_uplift"], rationale=rationale)

    def _score_market_demand(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 50.0
        reasons = []

        d = p.demographics
        if d.population_growth_pct > 2:
            score += 20
            reasons.append(f"Strong population growth ({d.population_growth_pct:.1f}%)")
        elif d.population_growth_pct > 1:
            score += 10
            reasons.append(f"Solid population growth ({d.population_growth_pct:.1f}%)")

        m = p.market
        if m.days_on_market > 0:
            if m.days_on_market < 30:
                score += 15
                reasons.append(f"Fast-selling market ({m.days_on_market} days on market)")
            elif m.days_on_market > 90:
                score -= 10
                reasons.append(f"Slow market ({m.days_on_market} days on market)")

        if m.price_growth_1yr_pct > 5:
            score += 10
            reasons.append(f"Strong price growth ({m.price_growth_1yr_pct:.1f}% p.a.)")

        score = max(0, min(score, 100))
        rationale = "; ".join(reasons) if reasons else "Insufficient market demand data"
        return ScoreBreakdown("Market Demand", score, self.WEIGHTS["market_demand"], rationale=rationale)

    def _score_infrastructure(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 60.0
        reasons = []

        inf = p.infrastructure
        if inf.nearest_school_km > 0 and inf.nearest_school_km <= 2:
            score += 15
            reasons.append("Close to school (family appeal for new lots)")
        if inf.nearest_shopping_centre_km > 0 and inf.nearest_shopping_centre_km <= 2:
            score += 10
            reasons.append("Close to shops")
        if inf.nearest_train_station_km > 0 and inf.nearest_train_station_km <= 2:
            score += 15
            reasons.append("Close to train station")

        score = min(score, 100)
        rationale = "; ".join(reasons) if reasons else "No infrastructure proximity data"
        return ScoreBreakdown("Infrastructure Access", score, self.WEIGHTS["infrastructure"], rationale=rationale)

    def _score_planning_risk(self, p: PropertyProfile) -> ScoreBreakdown:
        score = 70.0
        reasons = []

        if p.zoning.overlays:
            overlay_count = len(p.zoning.overlays)
            score -= overlay_count * 15
            reasons.append(f"{overlay_count} planning overlay(s) may complicate approval")

        if p.zoning.category.value == "residential_low":
            score = min(score + 10, 100)
            reasons.append("Low density zone - subdivision typically well-supported")

        score = max(0, score)
        rationale = "; ".join(reasons) if reasons else "Standard planning risk"
        return ScoreBreakdown("Planning Approval Risk", score, self.WEIGHTS["planning_risk"], rationale=rationale)

    def _estimate_financials(self, p: PropertyProfile) -> FinancialEstimate:
        fin = FinancialEstimate()
        fin.assumptions = [
            "Acquisition includes 5% stamp duty + 2% legal/settlement costs",
            "Subdivision costs: surveying ($5-15k), council fees ($5-20k), services ($20-50k/lot)",
            "New lots valued at 60-80% of area median house price",
            "Timeline: 6-18 months from purchase to lot sale",
        ]

        if p.valuation.land_value > 0:
            fin.estimated_acquisition_cost = p.valuation.land_value * 1.07

        if p.zoning.min_lot_size_sqm > 0 and p.lot.area_sqm > 0:
            potential_lots = int(p.lot.area_sqm / p.zoning.min_lot_size_sqm)
            if potential_lots >= 2:
                # Subdivision costs per new lot
                cost_per_lot = 35000  # survey + council + services avg
                fin.estimated_development_cost = cost_per_lot * (potential_lots - 1)

                if p.market.median_house_price > 0:
                    lot_value = p.market.median_house_price * 0.65
                    fin.estimated_revenue = lot_value * potential_lots

                    total_cost = fin.estimated_acquisition_cost + fin.estimated_development_cost
                    fin.estimated_profit = fin.estimated_revenue - total_cost
                    if total_cost > 0:
                        fin.estimated_roi_pct = (fin.estimated_profit / total_cost) * 100

        return fin

    def _identify_risks(self, p: PropertyProfile) -> list[RiskFactor]:
        risks = []

        if not p.zoning.permits_subdivision:
            risks.append(RiskFactor(
                "Zoning Prohibition", "high",
                "Current zoning does not permit subdivision"
            ))

        if p.lot.area_sqm > 0 and p.zoning.min_lot_size_sqm > 0:
            if p.lot.area_sqm < p.zoning.min_lot_size_sqm * 2:
                risks.append(RiskFactor(
                    "Lot Size", "high",
                    "Lot cannot accommodate even a two-lot subdivision at minimum lot size"
                ))

        risks.append(RiskFactor(
            "Service Connection Costs", "medium",
            "Each new lot requires separate water, sewer, power, and telecom connections"
        ))

        if p.zoning.overlays:
            risks.append(RiskFactor(
                "Planning Overlays", "medium",
                f"Overlays may restrict or complicate subdivision: {', '.join(p.zoning.overlays)}"
            ))

        risks.append(RiskFactor(
            "Market Timing", "medium",
            "Subdivision takes 6-18 months; market conditions may change"
        ))

        return risks

    def _generate_recommendations(self, p: PropertyProfile, score: float) -> list[str]:
        recs = []
        if score >= 70:
            recs.append("Strong subdivision candidate - commission a surveyor's feasibility report")
        elif score >= 50:
            recs.append("Moderate potential - verify minimum lot sizes with council before proceeding")
        else:
            recs.append("Weak subdivision candidate - investigate alternative strategies")

        if p.lot.area_sqm >= 1000:
            recs.append("Large lot may suit 3+ lot subdivision or combined subdivision + build strategy")

        if p.zoning.category.value in ("residential_low", "residential_medium"):
            recs.append("Consider 'build-and-subdivide' (Torrens/Strata) for higher returns than vacant lot sale")

        return recs

    def _calc_data_confidence(self, p: PropertyProfile) -> float:
        fields_present = 0
        total_fields = 6

        if p.zoning.zone_code:
            fields_present += 1
        if p.zoning.min_lot_size_sqm > 0:
            fields_present += 1
        if p.lot.area_sqm > 0:
            fields_present += 1
        if p.lot.frontage_m > 0:
            fields_present += 1
        if p.valuation.land_value > 0:
            fields_present += 1
        if p.market.median_house_price > 0:
            fields_present += 1

        return fields_present / total_fields
