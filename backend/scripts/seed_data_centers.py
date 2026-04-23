"""
生成模拟数据中心数据
运行: cd backend && uv run python scripts/seed_data_centers.py
"""
import json
import random
from datetime import datetime, timedelta

from app import create_app
from app.extensions.db import db
from app.models.data_center import DataCenter


# 模拟数据中心名称
DATA_CENTER_NAMES = [
    "北京亦庄数据中心", "北京酒仙桥数据中心", "北京中关村数据中心", "北京顺义数据中心",
    "上海外高桥数据中心", "上海宝山数据中心", "上海张江数据中心", "上海静安数据中心",
    "深圳南山数据中心", "深圳福田数据中心", "深圳龙岗数据中心", "深圳宝安数据中心",
    "广州科学城数据中心", "广州天河数据中心", "广州南沙数据中心", "广州白云数据中心",
    "杭州滨江数据中心", "杭州西湖数据中心", "杭州余杭数据中心", "杭州萧山数据中心",
    "成都双流数据中心", "成都高新数据中心", "成都天府数据中心", "成都龙泉数据中心",
    "武汉光谷数据中心", "武汉江汉数据中心", "武汉武昌数据中心", "武汉东西湖数据中心",
    "西安高新数据中心", "西安雁塔数据中心", "西安长安数据中心", "西安经开数据中心",
    "南京江北数据中心", "南京建邺数据中心", "南京江宁数据中心", "南京栖霞数据中心",
    "苏州工业园数据中心", "苏州高新区数据中心", "苏州吴中数据中心", "苏州昆山数据中心",
    "重庆两江数据中心", "重庆渝北数据中心", "重庆九龙坡数据中心", "重庆沙坪坝数据中心",
    "天津滨海数据中心", "天津西青数据中心", "天津武清数据中心", "天津东丽数据中心",
    "青岛海尔数据中心", "青岛黄岛数据中心", "青岛崂山数据中心", "青岛城阳数据中心",
    "大连软件园数据中心", "大连高新数据中心", "大连金州数据中心", "大连开发区数据中心",
    "厦门软件园数据中心", "厦门思明数据中心", "厦门湖里数据中心", "厦门海沧数据中心",
    "长沙高新区数据中心", "长沙岳麓数据中心", "长沙天心数据中心", "长沙雨花数据中心",
    "郑州航空港数据中心", "郑州郑东数据中心", "郑州金水数据中心", "郑州高新数据中心",
    "合肥高新数据中心", "合肥蜀山数据中心", "合肥庐阳数据中心", "合肥经开数据中心",
    "福州软件园数据中心", "福州鼓楼数据中心", "福州台江数据中心", "福州仓山数据中心",
    "南宁东盟数据中心", "南宁青秀数据中心", "南宁西乡塘数据中心", "南宁江南数据中心",
    "昆明呈贡数据中心", "昆明五华数据中心", "昆明官渡数据中心", "昆明西山数据中心",
    "贵阳花溪数据中心", "贵阳南明数据中心", "贵阳云岩数据中心", "贵阳观山湖数据中心",
    "石家庄鹿泉数据中心", "石家庄高新数据中心", "石家庄长安数据中心", "石家庄裕华数据中心",
    "太原综改数据中心", "太原小店数据中心", "太原迎泽数据中心", "太原万柏林数据中心",
    "兰州新区数据中心", "兰州城关数据中心", "兰州七里河数据中心", "兰州安宁数据中心",
    "银川中关村数据中心", "银川兴庆数据中心", "银川金凤数据中心", "银川西夏数据中心",
    "乌鲁木齐软件园数据中心", "乌鲁木齐天山数据中心", "乌鲁木齐沙依巴克数据中心", "乌鲁木齐新市数据中心",
    "拉萨经开数据中心", "拉萨城关数据中心", "拉萨堆龙德庆数据中心", "拉萨柳梧数据中心",
    "哈尔滨松北数据中心", "哈尔滨南岗数据中心", "哈尔滨道里数据中心", "哈尔滨香坊数据中心",
    "长春高新数据中心", "长春朝阳数据中心", "长春宽城数据中心", "长春绿园数据中心",
    "沈阳浑南数据中心", "沈阳和平数据中心", "沈阳沈河数据中心", "沈阳铁西数据中心",
    "呼和浩特和林数据中心", "呼和浩特新城数据中心", "呼和浩特回民数据中心", "呼和浩特玉泉数据中心",
]

# 颜色选项
COLORS = [
    "#85A5FF", "#87E8DE", "#B37FEB", "#FFADD2", "#D9D9D9"
]

# 模拟描述
DESCRIPTIONS = [
    "核心业务数据中心，承载企业级应用系统，提供高可用服务",
    "异地灾备数据中心，实现跨区域业务容灾与数据保护",
    "边缘计算节点，为终端用户提供低延迟访问体验",
    "AI训练数据中心，配备高端GPU集群，支持深度学习模型训练",
    "分布式存储数据中心，提供海量数据存储与备份服务",
    "CDN加速节点，承载静态资源缓存与全球加速服务",
    "混合云数据中心，支持弹性扩展与多云互联互通",
    "私有云数据中心，满足金融级合规与安全要求",
    "高性能计算中心，支撑科学计算与仿真模拟任务",
    "开发测试数据中心，为研发团队提供沙箱测试环境",
    "生产级数据中心，7x24小时不间断运行保障",
    "冷数据归档中心，存储历史数据与合规审计记录",
]


def load_regions():
    """加载地区数据"""
    with open("app/data/china_regions.level.min.json", "r", encoding="utf-8") as f:
        return json.load(f)


def generate_address(regions):
    """生成随机地址"""
    # 选择省份
    province = random.choice(regions)
    province_code = province["c"]
    province_name = province["n"]

    # 区县
    districts = province.get("d", [])
    if not districts:
        return None, None, None, None, None, None, None

    district = random.choice(districts)
    district_code = district["c"]
    district_name = district["n"]

    # 城市代码
    city_code = province_code[:2] + "01"  # 模拟城市代码
    # 城市同省份 - 直辖市模拟
    city_name = province_name if province_name in ["北京市", "天津市", "上海市", "重庆市"] else f"{province_name}市"

    address = f"{province_name}{city_name}{district_name}"

    return (
        address,
        province_code, province_name,
        city_code, city_name,
        district_code, district_name
    )


def seed(count: int = 20):
    """生成模拟数据"""
    app = create_app()
    with app.app_context():
        now = datetime.utcnow()

        # 创建两个默认数据中心（如不存在）
        defaults = [
            {"name": "开发中心", "description": "开发测试环境数据中心", "address": ""},
            {"name": "生产中心", "description": "生产环境数据中心", "address": ""},
        ]
        for d in defaults:
            existing = DataCenter.query.filter_by(name=d["name"], is_deleted=False).first()
            if not existing:
                dc = DataCenter(
                    name=d["name"],
                    description=d["description"],
                    address=d["address"],
                    color=COLORS[0],
                    is_default=False,
                    created_at=now,
                    updated_at=now,
                )
                db.session.add(dc)
                print(f"已创建默认数据中心: {d['name']}")

        db.session.commit()

        # 清空现有测试数据（保留默认）
        DataCenter.query.filter(
            DataCenter.name.notin_(["开发中心", "生产中心"])
        ).delete()
        db.session.commit()
        print(f"已清空现有测试数据")

        # 加载地区数据
        regions = load_regions()
        print(f"已加载地区数据")

        created = []

        for i in range(count):
            # 跳过名称重复
            name = DATA_CENTER_NAMES[i % len(DATA_CENTER_NAMES)]
            suffix = i // len(DATA_CENTER_NAMES) + 1
            if suffix > 1:
                name = f"{name} {suffix}"

            address, pc, pn, cc, cn, dc, dn = generate_address(regions)

            # 避免地址生成失败
            if not address:
                continue

            # 随机创建时间（30天内）
            days_ago = random.randint(0, 30)
            created_at = now - timedelta(days=days_ago)

            dc_obj = DataCenter(
                name=name,
                description=random.choice(DESCRIPTIONS),
                address=address,
                address_province_code=pc,
                address_province=pn,
                address_city_code=cc,
                address_city=cn,
                address_district_code=dc,
                address_district=dn,
                is_default=False,
                color=random.choice(COLORS),
                is_deleted=False,
                created_at=created_at,
                updated_at=created_at,
            )
            db.session.add(dc_obj)
            created.append(dc_obj)

        db.session.commit()
        print(f"已创建 {len(created)} 条数据中心模拟数据")

        # 打印结果
        for dc in DataCenter.query.filter_by(is_deleted=False).order_by(DataCenter.id).all():
            print(f"  - {dc.name} ({dc.address or '无地址'})")


if __name__ == "__main__":
    import sys
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    seed(count)