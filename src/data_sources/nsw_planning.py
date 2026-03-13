"""NSW Planning Portal data connector.

Fetches zoning, lot, and DA data from the NSW ePlanning ArcGIS REST services.
"""

from __future__ import annotations

from config.settings import NSW_PLANNING_API, NSW_ZONE_MAP
from src.data_sources.base import DataSourceBase
from src.models.property import LotInfo, ZoneCategory, ZoningInfo

ZONING_SERVICE = f"{NSW_PLANNING_API}/ePlanning/Planning_Portal_Principal_Planning/MapServer"
LOT_SERVICE = f"{NSW_PLANNING_API}/ePlanning/Planning_Portal_Lot/MapServer"


class NSWPlanningSource(DataSourceBase):
    """Connector for NSW Planning Portal ArcGIS services."""

    source_name = "NSW Planning"

    def test_connection(self) -> bool:
        result = self._fetch_json(f"{ZONING_SERVICE}?f=json", use_cache=False)
        return result is not None

    def get_zoning_at_point(self, lat: float, lon: float) -> ZoningInfo:
        """Query the zoning layer at a lat/lon point.

        Uses the ArcGIS REST API identify/query operation on the
        Land Zoning layer of the Planning Portal MapServer.
        """
        url = f"{ZONING_SERVICE}/0/query"
        params = {
            "geometry": f"{lon},{lat}",
            "geometryType": "esriGeometryPoint",
            "inSR": "4326",
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "SYM_CODE,LAY_CLASS,LZN_ZONE,LZN_FSR,LZN_HGT,LZN_LSZ",
            "returnGeometry": "false",
            "f": "json",
        }
        data = self._fetch_json(url, params)
        return self._parse_zoning_response(data)

    def _parse_zoning_response(self, data: dict | None) -> ZoningInfo:
        info = ZoningInfo()
        if not data or "features" not in data or not data["features"]:
            return info

        attrs = data["features"][0].get("attributes", {})
        zone_code = attrs.get("LZN_ZONE", "") or attrs.get("SYM_CODE", "")

        # Extract the zone prefix (e.g., "R2" from "R2 Low Density Residential")
        zone_prefix = zone_code.split(" ")[0].split("-")[0].upper() if zone_code else ""

        info.zone_code = zone_code
        if zone_prefix in NSW_ZONE_MAP:
            name, cat, rooming, subdiv, multi = NSW_ZONE_MAP[zone_prefix]
            info.zone_name = name
            info.category = ZoneCategory(cat)
            info.permits_rooming = rooming
            info.permits_subdivision = subdiv
            info.permits_multi_dwelling = multi

        fsr = attrs.get("LZN_FSR")
        if fsr:
            try:
                info.max_fsr = float(str(fsr).replace(":1", ""))
            except ValueError:
                pass

        hgt = attrs.get("LZN_HGT")
        if hgt:
            try:
                info.max_height_m = float(str(hgt).replace("m", "").strip())
            except ValueError:
                pass

        lsz = attrs.get("LZN_LSZ")
        if lsz:
            try:
                info.min_lot_size_sqm = float(str(lsz).replace("sqm", "").strip())
            except ValueError:
                pass

        return info

    def get_lot_info_at_point(self, lat: float, lon: float) -> LotInfo:
        """Query lot/parcel info at a point from the Lot service."""
        url = f"{LOT_SERVICE}/0/query"
        params = {
            "geometry": f"{lon},{lat}",
            "geometryType": "esriGeometryPoint",
            "inSR": "4326",
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "LOT,PLAN,AREA,SHAPE_Area",
            "returnGeometry": "false",
            "f": "json",
        }
        data = self._fetch_json(url, params)
        return self._parse_lot_response(data)

    def _parse_lot_response(self, data: dict | None) -> LotInfo:
        info = LotInfo()
        if not data or "features" not in data or not data["features"]:
            return info

        attrs = data["features"][0].get("attributes", {})
        info.lot_number = str(attrs.get("LOT", ""))
        info.plan_number = str(attrs.get("PLAN", ""))

        area = attrs.get("AREA") or attrs.get("SHAPE_Area")
        if area:
            try:
                info.area_sqm = float(area)
            except ValueError:
                pass

        return info

    def get_recent_das(
        self, lga: str, da_type: str = "", limit: int = 50
    ) -> list[dict]:
        """Fetch recent development applications for an LGA.

        da_type can filter to specific development types like
        'boarding house', 'subdivision', 'affordable housing'.
        """
        # NSW DA data is primarily via the DA Tracker web interface.
        # Some councils publish DA data as open data CSVs on data.gov.au.
        # This is a placeholder for the actual query.
        return []
