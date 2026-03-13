"""Victorian planning data connector.

Fetches zoning and property data from VicPlan and DataVic.
"""

from __future__ import annotations

from config.settings import VIC_ZONE_MAP
from src.data_sources.base import DataSourceBase
from src.models.property import LotInfo, ZoneCategory, ZoningInfo

VICPLAN_WFS = "https://mapshare.vic.gov.au/webservice/wfs"


class VICPlanningSource(DataSourceBase):
    """Connector for Victorian planning data via VicPlan WFS."""

    source_name = "VIC Planning"

    def test_connection(self) -> bool:
        params = {"service": "WFS", "request": "GetCapabilities"}
        result = self._fetch_json(VICPLAN_WFS, params, use_cache=False)
        return result is not None

    def get_zoning_at_point(self, lat: float, lon: float) -> ZoningInfo:
        """Query VicPlan WFS for zoning at a point.

        VicPlan uses GDA2020 / MGA zone coordinates. We send WGS84 (EPSG:4326)
        and request the service transform via srsName.
        """
        # WFS GetFeature with a point filter
        bbox = f"{lon - 0.0001},{lat - 0.0001},{lon + 0.0001},{lat + 0.0001}"
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": "planning:PLANNING_SCHEME_ZONES",
            "bbox": bbox,
            "srsName": "EPSG:4326",
            "outputFormat": "application/json",
            "count": "1",
        }
        data = self._fetch_json(VICPLAN_WFS, params)
        return self._parse_zoning(data)

    def _parse_zoning(self, data: dict | None) -> ZoningInfo:
        info = ZoningInfo()
        if not data or "features" not in data or not data["features"]:
            return info

        props = data["features"][0].get("properties", {})
        zone_code = props.get("ZONE_CODE", "")

        info.zone_code = zone_code
        if zone_code in VIC_ZONE_MAP:
            name, cat, rooming, subdiv, multi = VIC_ZONE_MAP[zone_code]
            info.zone_name = name
            info.category = ZoneCategory(cat)
            info.permits_rooming = rooming
            info.permits_subdivision = subdiv
            info.permits_multi_dwelling = multi

        return info

    def get_lot_info_at_point(self, lat: float, lon: float) -> LotInfo:
        """Query parcel/lot data from VicPlan WFS."""
        bbox = f"{lon - 0.0001},{lat - 0.0001},{lon + 0.0001},{lat + 0.0001}"
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": "planning:PARCEL_VIEW",
            "bbox": bbox,
            "srsName": "EPSG:4326",
            "outputFormat": "application/json",
            "count": "1",
        }
        data = self._fetch_json(VICPLAN_WFS, params)
        return self._parse_lot(data)

    def _parse_lot(self, data: dict | None) -> LotInfo:
        info = LotInfo()
        if not data or "features" not in data or not data["features"]:
            return info

        props = data["features"][0].get("properties", {})
        info.lot_number = str(props.get("LOT_NUMBER", ""))
        info.plan_number = str(props.get("PLAN_NUMBER", ""))

        area = props.get("PARCEL_AREA")
        if area:
            try:
                info.area_sqm = float(area)
            except (ValueError, TypeError):
                pass

        return info
