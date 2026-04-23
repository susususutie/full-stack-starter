import json
from copy import deepcopy
from functools import lru_cache
from pathlib import Path

from app.common.exception.base import ParamsError


DATA_FILE = (
    Path(__file__).resolve().parents[2] / "data" / "china_regions.level.min.json"
)
PLACEHOLDER_DISTRICT_NAMES = {"市辖区"}


class RegionService:
    @staticmethod
    def get_region_options() -> list[dict]:
        catalog = _load_region_catalog()
        return deepcopy(catalog["options"])

    @staticmethod
    def normalize_address(address) -> dict:
        if address in (None, ""):
            return {
                "address_province_code": None,
                "address_province": None,
                "address_city_code": None,
                "address_city": None,
                "address_district_code": None,
                "address_district": None,
                "address_detail": None,
            }
        if not isinstance(address, dict):
            raise ParamsError(message="地址必须为地区对象")

        province_code = RegionService._normalize_code(
            address.get("provinceCode"), "省"
        )
        city_code = RegionService._normalize_code(address.get("cityCode"), "市")
        district_code = RegionService._normalize_code(
            address.get("districtCode"), "区"
        )
        detail = address.get("detail")
        if isinstance(detail, str):
            detail = detail.strip() or None

        if any((province_code, city_code, district_code)) and not all(
            (province_code, city_code, district_code)
        ):
            raise ParamsError(message="地址需完整选择省、市、区")

        if not province_code:
            return RegionService.normalize_address(None)

        catalog = _load_region_catalog()
        province = catalog["province_index"].get(province_code)
        city = catalog["city_index"].get(city_code)
        district = catalog["district_index"].get(district_code)

        if not province or not city or not district:
            raise ParamsError(message="地址所选行政区不存在")
        if city["provinceCode"] != province_code:
            raise ParamsError(message="地址所选行政区层级不匹配")
        if district["provinceCode"] != province_code or district["cityCode"] != city_code:
            raise ParamsError(message="地址所选行政区层级不匹配")

        return {
            "address_province_code": province["code"],
            "address_province": province["name"],
            "address_city_code": city["code"],
            "address_city": city["name"],
            "address_district_code": district["code"],
            "address_district": district["name"],
            "address_detail": detail,
        }

    @staticmethod
    def _normalize_code(value, field_name: str) -> str | None:
        if value in (None, ""):
            return None
        if not isinstance(value, str):
            raise ParamsError(message=f"{field_name}编码必须为字符串")
        normalized = value.strip()
        if not normalized:
            return None
        return normalized


@lru_cache(maxsize=1)
def _load_region_catalog() -> dict:
    raw_provinces = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    options = []
    province_index = {}
    city_index = {}
    district_index = {}

    for raw_province in raw_provinces:
        province_code = raw_province["c"]
        province_name = raw_province["n"]
        province_node = {
            "code": province_code,
            "name": province_name,
            "children": [],
        }
        province_index[province_code] = {
            "code": province_code,
            "name": province_name,
        }

        raw_children = raw_province.get("d") or []
        if raw_children and all("d" not in item for item in raw_children):
            city_code = _derive_direct_city_code(province_code)
            city_node = {
                "code": city_code,
                "name": province_name,
                "children": _build_district_nodes(
                    raw_children,
                    province_code=province_code,
                    city_code=city_code,
                    district_index=district_index,
                ),
            }
            city_index[city_code] = {
                "code": city_code,
                "name": province_name,
                "provinceCode": province_code,
            }
            if city_node["children"]:
                province_node["children"].append(city_node)
        else:
            for raw_city in raw_children:
                city_code = raw_city["c"]
                city_name = raw_city["n"]
                city_node = {
                    "code": city_code,
                    "name": city_name,
                    "children": _build_district_nodes(
                        raw_city.get("d") or [],
                        province_code=province_code,
                        city_code=city_code,
                        district_index=district_index,
                    ),
                }
                city_index[city_code] = {
                    "code": city_code,
                    "name": city_name,
                    "provinceCode": province_code,
                }
                if city_node["children"]:
                    province_node["children"].append(city_node)

        options.append(province_node)

    return {
        "options": options,
        "province_index": province_index,
        "city_index": city_index,
        "district_index": district_index,
    }


def _build_district_nodes(
    raw_districts: list[dict],
    *,
    province_code: str,
    city_code: str,
    district_index: dict,
) -> list[dict]:
    districts = []
    for raw_district in raw_districts:
        district_name = raw_district["n"]
        if district_name in PLACEHOLDER_DISTRICT_NAMES:
            continue
        district_code = raw_district["c"]
        district_node = {
            "code": district_code,
            "name": district_name,
        }
        district_index[district_code] = {
            "code": district_code,
            "name": district_name,
            "provinceCode": province_code,
            "cityCode": city_code,
        }
        districts.append(district_node)
    return districts


def _derive_direct_city_code(province_code: str) -> str:
    return f"{province_code[:2]}0100"
