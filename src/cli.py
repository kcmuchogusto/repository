"""Command-line interface for PropPredict AU."""

from __future__ import annotations

import json
import sys

import click

from src.models.property import DevelopmentType, Location, State
from src.scoring.engine import ScoringEngine
from src.scoring.report import (
    format_area_scan_report,
    format_comparison_report,
    format_opportunity_report,
)


DEV_TYPE_MAP = {
    "rooming": DevelopmentType.ROOMING_ACCOMMODATION,
    "subdivision": DevelopmentType.SUBDIVISION,
    "affordable": DevelopmentType.AFFORDABLE_HOUSING,
}


@click.group()
@click.version_option(version="0.1.0")
def main():
    """PropPredict AU - Australian Property Development Opportunity Predictor.

    Analyses locations across Australia to identify profitable opportunities
    for rooming accommodation, block subdivision, and affordable housing
    using publicly available data.
    """
    pass


@main.command()
@click.option("--lat", type=float, required=True, help="Latitude")
@click.option("--lon", type=float, required=True, help="Longitude")
@click.option("--address", default="", help="Street address (optional)")
@click.option("--suburb", default="", help="Suburb name")
@click.option("--postcode", default="", help="Postcode")
@click.option("--state", type=click.Choice(["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]),
              required=True, help="State")
@click.option("--type", "dev_type", type=click.Choice(["rooming", "subdivision", "affordable", "all"]),
              default="all", help="Development type to analyse")
@click.option("--json-output", is_flag=True, help="Output as JSON instead of text report")
def analyze(lat, lon, address, suburb, postcode, state, dev_type, json_output):
    """Analyse a specific location for development opportunities."""
    location = Location(
        latitude=lat,
        longitude=lon,
        address=address,
        suburb=suburb,
        postcode=postcode,
        state=State(state),
    )

    engine = ScoringEngine()

    if dev_type == "all":
        dev_types = None
    else:
        dev_types = [DEV_TYPE_MAP[dev_type]]

    results = engine.analyze_location(location, dev_types)

    if json_output:
        _output_json(results)
    else:
        if dev_type == "all":
            click.echo(format_comparison_report(results))
        else:
            for r in results:
                click.echo(format_opportunity_report(r))


@main.command()
@click.option("--lat", type=float, required=True, help="Latitude")
@click.option("--lon", type=float, required=True, help="Longitude")
@click.option("--address", default="", help="Street address")
@click.option("--suburb", default="", help="Suburb name")
@click.option("--postcode", default="", help="Postcode")
@click.option("--state", type=click.Choice(["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]),
              required=True, help="State")
def compare(lat, lon, address, suburb, postcode, state):
    """Compare all three development strategies for a location."""
    location = Location(
        latitude=lat,
        longitude=lon,
        address=address,
        suburb=suburb,
        postcode=postcode,
        state=State(state),
    )

    engine = ScoringEngine()
    results = engine.compare_strategies(location)
    click.echo(format_comparison_report(results))


@main.command()
@click.option("--file", "input_file", type=click.Path(exists=True), required=True,
              help="JSON file with list of locations to scan")
@click.option("--area-name", required=True, help="Name for the scan area")
@click.option("--type", "dev_type", type=click.Choice(["rooming", "subdivision", "affordable", "all"]),
              default="all", help="Development type to analyse")
@click.option("--top", type=int, default=10, help="Show top N results")
def scan(input_file, area_name, dev_type, top):
    """Scan multiple locations from a JSON file for opportunities."""
    with open(input_file) as f:
        data = json.load(f)

    locations = []
    for item in data:
        locations.append(Location(
            latitude=item["lat"],
            longitude=item["lon"],
            address=item.get("address", ""),
            suburb=item.get("suburb", ""),
            postcode=item.get("postcode", ""),
            state=State(item.get("state", "NSW")),
            sa2_code=item.get("sa2_code", ""),
        ))

    engine = ScoringEngine()
    dev_types = None if dev_type == "all" else [DEV_TYPE_MAP[dev_type]]
    result = engine.scan_area(area_name, locations, dev_types)
    result.opportunities = result.opportunities[:top]
    click.echo(format_area_scan_report(result))


@main.command()
def datasources():
    """List available data sources and their connection status."""
    from src.data_sources.abs_census import ABSCensusSource
    from src.data_sources.nsw_planning import NSWPlanningSource
    from src.data_sources.qld_planning import QLDPlanningSource
    from src.data_sources.rental_data import RentalDataSource
    from src.data_sources.vic_planning import VICPlanningSource

    sources = [
        ("ABS Census/Statistics", ABSCensusSource()),
        ("NSW Planning Portal", NSWPlanningSource()),
        ("VIC Planning (VicPlan)", VICPlanningSource()),
        ("QLD Planning/Cadastral", QLDPlanningSource()),
        ("State Rental Reports", RentalDataSource()),
    ]

    click.echo("\nData Sources:")
    click.echo(f"{'Source':<30} {'Status':<10}")
    click.echo("-" * 40)
    for name, source in sources:
        try:
            ok = source.test_connection()
            status = "OK" if ok else "FAIL"
        except Exception:
            status = "ERROR"
        click.echo(f"{name:<30} {status:<10}")
    click.echo()


def _output_json(results: list) -> None:
    """Serialize results to JSON for programmatic consumption."""
    import dataclasses

    def _serialize(obj):
        if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
            return dataclasses.asdict(obj)
        if hasattr(obj, "value"):
            return obj.value
        raise TypeError(f"Object of type {type(obj)} is not serializable")

    click.echo(json.dumps(
        [_serialize(r) for r in results],
        indent=2,
        default=_serialize,
    ))


if __name__ == "__main__":
    main()
