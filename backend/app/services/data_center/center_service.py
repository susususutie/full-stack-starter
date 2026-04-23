from app.common.constants import (
    DATA_CENTER_COLOR_OPTIONS,
    DEFAULT_DATA_CENTER_COLOR,
)
from app.common.exception.base import OperationFailed, ParamsError
from app.extensions.db import db, db_commit, db_flush
from app.models.audit_log import AuditLog
from app.models.data_center import DataCenter
from app.services.data_center.region_service import RegionService


class CenterService:
    @staticmethod
    def get_region_options() -> list[dict]:
        return RegionService.get_region_options()

    @staticmethod
    def create_center(data: dict) -> dict:
        clean_data = CenterService._clean_center_data(data, required_name=True)
        CenterService._check_name_duplicate(clean_data["name"])

        center = DataCenter.create(clean_data)
        db_flush("创建数据中心失败")
        CenterService._create_audit_log(
            "create",
            center.id,
            f"创建数据中心: {center.name}",
        )
        db_commit()
        return CenterService._serialize_center(center)

    @staticmethod
    def get_center_page(args: dict) -> dict:
        page = CenterService._positive_int(args.get("page"), "page", default=1)
        per_page = CenterService._positive_int(
            args.get("per_page"), "per_page", default=10
        )
        name = (args.get("name") or "").strip()

        query = DataCenter.query.filter(DataCenter.is_deleted.is_(False))
        if name:
            query = query.filter(DataCenter.name.like(f"%{name}%"))

        pagination = query.order_by(DataCenter.id.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )
        return {
            "items": [
                CenterService._serialize_center(center)
                for center in pagination.items
            ],
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
        }

    @staticmethod
    def get_center_detail(center_id: int) -> dict:
        center = CenterService._get_existing_center(center_id)
        return CenterService._serialize_center(center)

    @staticmethod
    def update_center(center_id: int, data: dict) -> dict:
        center = CenterService._get_existing_center(center_id)
        clean_data = CenterService._clean_center_data(data, required_name=False)

        if not clean_data:
            raise ParamsError(message="更新内容不能为空")

        new_name = clean_data.get("name")
        if new_name and new_name != center.name:
            CenterService._check_name_duplicate(new_name, exclude_id=center.id)

        center.update(clean_data)
        CenterService._create_audit_log(
            "update",
            center.id,
            f"更新数据中心: {center.name}",
        )
        db_commit()
        return CenterService._serialize_center(center)

    @staticmethod
    def get_delete_info(center_id: int) -> dict:
        center = DataCenter.query.filter(
            DataCenter.id == center_id,
            DataCenter.is_deleted.is_(False),
        ).first()
        if not center:
            return {
                "can_delete": False,
                "reason": "数据中心不存在",
            }
        if center.is_default:
            return {
                "can_delete": False,
                "reason": "默认数据中心不能删除",
            }
        return {
            "can_delete": True,
            "reason": "",
        }

    @staticmethod
    def delete_center(center_id: int) -> dict:
        center = CenterService._get_existing_center(center_id)
        if center.is_default:
            raise OperationFailed(message="默认数据中心不能删除")

        center.soft_delete()
        CenterService._create_audit_log(
            "delete",
            center.id,
            f"删除数据中心: {center.name}",
        )
        db_commit()
        return {}

    @staticmethod
    def _get_existing_center(center_id: int) -> DataCenter:
        center = DataCenter.query.filter(
            DataCenter.id == center_id,
            DataCenter.is_deleted.is_(False),
        ).first()
        if not center:
            raise ParamsError(message="数据中心不存在")
        return center

    @staticmethod
    def _check_name_duplicate(name: str, exclude_id: int | None = None):
        query = DataCenter.query.filter(
            DataCenter.name == name,
            DataCenter.is_deleted.is_(False),
        )
        if exclude_id is not None:
            query = query.filter(DataCenter.id != exclude_id)
        if query.first():
            raise ParamsError(message="数据中心名称已存在")

    @staticmethod
    def _serialize_center(center: DataCenter) -> dict:
        return {
            "id": center.id,
            "name": center.name,
            "description": center.description,
            "address": CenterService._serialize_address(center),
            "is_default": center.is_default,
            "color": center.color,
        }

    @staticmethod
    def _clean_center_data(data: dict, required_name: bool) -> dict:
        data = data or {}
        allowed_fields = {"name", "description", "address", "is_default", "color"}
        clean_data = {}

        for key in allowed_fields:
            if key not in data:
                continue
            value = data.get(key)
            if key == "address":
                clean_data.update(CenterService._normalize_address(value))
                continue
            if isinstance(value, str):
                value = value.strip()
            clean_data[key] = value

        name = clean_data.get("name")
        if required_name and not name:
            raise ParamsError(message="数据中心名称不能为空")
        if "name" in clean_data and not name:
            raise ParamsError(message="数据中心名称不能为空")

        if "color" not in clean_data:
            if required_name:
                clean_data["color"] = DEFAULT_DATA_CENTER_COLOR
            return clean_data

        color = clean_data.get("color") or DEFAULT_DATA_CENTER_COLOR
        if color not in DATA_CENTER_COLOR_OPTIONS:
            raise ParamsError(message="数据中心颜色不在允许范围内")
        clean_data["color"] = color

        return clean_data

    @staticmethod
    def _serialize_address(center: DataCenter) -> dict | None:
        parts = {
            "provinceCode": center.address_province_code,
            "provinceName": center.address_province,
            "cityCode": center.address_city_code,
            "cityName": center.address_city,
            "districtCode": center.address_district_code,
            "districtName": center.address_district,
            "detail": center.address_detail,
        }
        if any(v for k, v in parts.items() if k != "detail"):
            return parts
        return None

    @staticmethod
    def _normalize_address(address) -> dict:
        return RegionService.normalize_address(address)

    @staticmethod
    def _positive_int(value, field_name: str, default: int) -> int:
        if value in (None, ""):
            return default
        try:
            number = int(value)
        except (TypeError, ValueError) as exc:
            raise ParamsError(message=f"{field_name}必须为正整数") from exc
        if number <= 0:
            raise ParamsError(message=f"{field_name}必须为正整数")
        return number

    @staticmethod
    def _create_audit_log(action_type: str, resource_id: int, content: str):
        AuditLog.create(
            {
                "action_type": action_type,
                "resource_type": "data_center",
                "resource_id": resource_id,
                "content": content,
            }
        )
