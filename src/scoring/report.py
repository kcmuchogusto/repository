"""Report generation for development opportunity analysis."""

from __future__ import annotations

from src.models.results import AreaScanResult, DevelopmentOpportunity


def format_opportunity_report(opp: DevelopmentOpportunity) -> str:
    """Format a single opportunity as a readable text report."""
    lines = []
    dt_name = opp.development_type.value.replace("_", " ").title()

    lines.append(f"{'=' * 70}")
    lines.append(f"  {dt_name} Analysis")
    lines.append(f"  {opp.location.address or opp.location.suburb}, {opp.location.state}")
    lines.append(f"{'=' * 70}")
    lines.append("")
    lines.append(f"  Overall Score: {opp.overall_score:.0f}/100  (Grade: {opp.grade})")
    lines.append(f"  Data Confidence: {opp.data_confidence:.0%}")
    lines.append("")

    # Score breakdown
    lines.append("  Score Breakdown:")
    lines.append(f"  {'Factor':<30} {'Score':>6} {'Weight':>7} {'Weighted':>8}")
    lines.append(f"  {'-' * 55}")
    for s in opp.score_breakdown:
        lines.append(
            f"  {s.factor:<30} {s.score:>5.0f}  {s.weight:>6.0%}  {s.weighted_score:>7.1f}"
        )
        if s.rationale:
            # Wrap rationale to fit width
            for i in range(0, len(s.rationale), 60):
                lines.append(f"    -> {s.rationale[i:i+60]}")
    lines.append("")

    # Financial estimates
    fin = opp.financials
    if fin.estimated_acquisition_cost > 0 or fin.estimated_revenue > 0:
        lines.append("  Financial Estimates:")
        if fin.estimated_acquisition_cost > 0:
            lines.append(f"    Acquisition Cost:    ${fin.estimated_acquisition_cost:>12,.0f}")
        if fin.estimated_development_cost > 0:
            lines.append(f"    Development Cost:    ${fin.estimated_development_cost:>12,.0f}")
        if fin.estimated_revenue > 0:
            lines.append(f"    Est. Revenue/Income: ${fin.estimated_revenue:>12,.0f}")
        if fin.estimated_profit != 0:
            lines.append(f"    Est. Profit/Net:     ${fin.estimated_profit:>12,.0f}")
        if fin.estimated_roi_pct != 0:
            lines.append(f"    Est. ROI:            {fin.estimated_roi_pct:>12.1f}%")
        lines.append("")
        lines.append("    Assumptions:")
        for a in fin.assumptions:
            lines.append(f"      - {a}")
        lines.append("")

    # Risks
    if opp.risks:
        lines.append("  Risk Factors:")
        for r in opp.risks:
            icon = {"high": "[!]", "medium": "[~]", "low": "[ ]"}.get(r.severity, "[ ]")
            lines.append(f"    {icon} {r.name} ({r.severity}): {r.description}")
        lines.append("")

    # Recommendations
    if opp.recommendations:
        lines.append("  Recommendations:")
        for i, rec in enumerate(opp.recommendations, 1):
            lines.append(f"    {i}. {rec}")
        lines.append("")

    return "\n".join(lines)


def format_comparison_report(
    opportunities: list[DevelopmentOpportunity],
) -> str:
    """Format a strategy comparison for a single location."""
    lines = []

    if not opportunities:
        return "No opportunities to compare."

    loc = opportunities[0].location
    lines.append(f"{'=' * 70}")
    lines.append(f"  Strategy Comparison")
    lines.append(f"  {loc.address or loc.suburb}, {loc.state}")
    lines.append(f"{'=' * 70}")
    lines.append("")

    lines.append(f"  {'Strategy':<30} {'Score':>6} {'Grade':>6} {'Est. ROI':>10}")
    lines.append(f"  {'-' * 55}")

    for opp in opportunities:
        dt_name = opp.development_type.value.replace("_", " ").title()
        roi = f"{opp.financials.estimated_roi_pct:.1f}%" if opp.financials.estimated_roi_pct else "N/A"
        lines.append(f"  {dt_name:<30} {opp.overall_score:>5.0f}  {opp.grade:>5}  {roi:>10}")
    lines.append("")

    best = opportunities[0]
    best_name = best.development_type.value.replace("_", " ").title()
    lines.append(f"  Best Strategy: {best_name} (Score: {best.overall_score:.0f})")
    lines.append("")

    # Detailed reports for each
    for opp in opportunities:
        lines.append(format_opportunity_report(opp))

    return "\n".join(lines)


def format_area_scan_report(scan: AreaScanResult) -> str:
    """Format an area scan showing top opportunities."""
    lines = []

    lines.append(f"{'=' * 70}")
    lines.append(f"  Area Scan: {scan.area_name} ({scan.state})")
    lines.append(f"  Properties Scanned: {scan.total_properties_scanned}")
    lines.append(f"  Data Sources: {', '.join(scan.data_sources_used)}")
    lines.append(f"{'=' * 70}")
    lines.append("")

    if not scan.opportunities:
        lines.append("  No opportunities found.")
        return "\n".join(lines)

    lines.append(f"  Top Opportunities:")
    lines.append(f"  {'#':>3} {'Location':<25} {'Type':<22} {'Score':>6} {'Grade':>6}")
    lines.append(f"  {'-' * 65}")

    for i, opp in enumerate(scan.opportunities[:20], 1):
        loc_str = opp.location.suburb or opp.location.address or "Unknown"
        dt_name = opp.development_type.value.replace("_", " ").title()
        lines.append(f"  {i:>3} {loc_str:<25} {dt_name:<22} {opp.overall_score:>5.0f}  {opp.grade:>5}")

    lines.append("")
    return "\n".join(lines)
