"""Queensland planning data connector.

Fetches zoning and property data from QLD Globe and data.qld.gov.au.
"""

from __future__ import annotations

from config.settings import QLD_ZONE_MAP
from src.data_sources.base import DataSourceBase
from src.models.property import LotInfo, ZoneCategory, ZoningInfo

QLD_WFS = "https://spatial-gis.information.qld.gov.au/arcgis/services/PlanningCadastre/LandParcelPropertyFramework/MapServer/WFSServer"


class QLDPlanningSource(DataSourceBase):
    """Connector for QLD planning and cadastral data."""

    source_name = "QLD Planning"

    def test_connection(self) -> bool:
        params = {"service": "WFS", "request": "GetCapabilities"}
        result = self._fetch_json(QLD_WFS, params, use_cache=False)
        return result is not None

    def get_zoning_at_point(self, lat: float, lon: float) -> ZoningInfo:
        """Query QLD planning scheme zoning at a point."""
        bbox = f"{lon - 0.0001},{lat - 0.0001},{lon + 0.0001},{lat + 0.0001}"
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": "PlanningCadastre_LandParcelPropertyFramework:Zones",
            "bbox": bbox,
            "srsName": "EPSG:4326",
            "outputFormat": "application/json",
            "count": "1",
        }
        data = self._fetch_json(QLD_WFS, params)
        return self._parse_zoning(data)

    def _parse_zoning(self, data: dict | None) -> ZoningInfo:
        info = ZoningInfo()
        if not data or "features" not in data or not data["features"]:
            return info

        props = data["features"][0].get("properties", {})
        zone_code = props.get("ZONE_CODE", "")

        info.zone_code = zone_code
        prefix = zone_code.split("_")[0].upper() if zone_code else ""
        if prefix in QLD_ZONE_MAP:
            name, cat, rooming, subdiv, multi = QLD_ZONE_MAP[prefix]
            info.zone_name = name
            info.category = ZoneCategory(cat)
            info.permits_rooming = rooming
            info.permits_subdivision = subdiv
            info.permits_multi_dwelling = multi

        return info

    def get_lot_info_at_point(self, lat: float, lon: float) -> LotInfo:
        """Query lot/parcel data from QLD spatial services."""
        bbox = f"{lon - 0.0001},{lat - 0.0001},{lon + 0.0001},{lat + 0.0001}"
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": "PlanningCadastre_LandParcelPropertyFramework:Lot_Plan",
            "bbox": bbox,
            "srsName": "EPSG:4326",
            "outputFormat": "application/json",
            "count": "1",
        }
        data = self._fetch_json(QLD_WFS, params)
        return self._parse_lot(data)

    def _parse_lot(self, data: dict | None) -> LotInfo:
        info = LotInfo()
        if not data or "features" not in data or not data["features"]:
            return info

        props = data["features"][0].get("properties", {})
        info.lot_number = str(props.get("LOT", ""))
        info.plan_number = str(props.get("PLAN", ""))

        area = props.get("AREA_M2") or props.get("SHAPE_Area")
        if area:
            try:
                info.area_sqm = float(area)
            except (ValueError, TypeError):
                pass

        return info
