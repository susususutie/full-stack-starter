# 数据中心拓扑功能设计方案

## 需求总结

- **拓扑类型**：数据备份拓扑（数据中心之间的备份关系）
- **数据来源**：手动配置（用户自行添加关系）
- **布局方式**：层次布局（自动排列）
- **关系类型**：备份关系（源端 -> 目标端 表示两中心间存在备份关系）

---

## 1. 数据库层设计

### 新增表 `data_center_topology`

```python
# backend/app/models/topology.py
class DataCenterTopology(db.Model):
    __tablename__ = "data_center_topology"
    
    id = db.Column(BigInteger, primary_key=True, autoincrement=True)
    
    # 源端数据中心
    center_a_id = db.Column(BigInteger, db.ForeignKey("data_center.id"), nullable=False)
    # 目标端数据中心
    center_b_id = db.Column(BigInteger, db.ForeignKey("data_center.id"), nullable=False)
    
    # 关系类型：backup（备份关系）
    relation_type = db.Column(db.String(32), default="backup", nullable=False)
    
    # 关系描述/备注
    description = db.Column(db.String(255))
    
    # 是否启用
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))
    
    # 唯一约束：防止重复关系
    __table_args__ = (
        db.UniqueConstraint("center_a_id", "center_b_id", name="uq_topology_pair"),
    )
```

### 数据校验
- `source_center_id != target_center_id`（源端和目标端不能相同）
- 关联的数据中心必须存在且未删除

---

## 2. API 层设计

### 后端接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/data-centers/topology` | 获取拓扑图数据（节点 + 边） |
| POST | `/data-centers/topology/relations` | 添加拓扑关系 |
| PUT | `/data-centers/topology/relations/{id}` | 更新拓扑关系 |
| DELETE | `/data-centers/topology/relations/{id}` | 删除拓扑关系 |

### 响应数据结构

```json
// GET /data-centers/topology 响应
{
  "nodes": [
    {
      "id": 1,
      "name": "华东数据中心",
      "address": "上海市浦东新区",
      "color": "#1677ff",
      "x": 100,
      "y": 200
    }
  ],
  "edges": [
    {
      "id": 1,
      "source": 1,
      "target": 2,
      "relationType": "backup",
      "description": "实时备份"
    }
  ]
}
```

---

## 3. 前端页面设计

### 路由
- `/data-centers/topology` — 拓扑图页面

### 使用的库
- **@ant-design/charts** 或 **react-xflow** — 拓扑图渲染
- 推荐使用 **@ant-design/charts** 的 `FlowChart` 或类似组件

### 功能点

1. **拓扑图展示**
   - 以数据中心为节点，备份关系为边
   - 自动层次布局
   - 节点显示名称、颜色

2. **关系管理**
   - 点击节点可查看/编辑与其关联的关系
   - 支持添加新关系（选择源节点 + 目标节点）
   - 支持删除关系

3. **可视化增强**
   - 节点颜色与数据中心颜色一致
   - 边用虚线/箭头表示备份方向（可选显示）

---

## 4. 实现文件清单

| 文件路径 | 说明 |
|----------|------|
| `backend/app/models/topology.py` | 新增拓扑模型 |
| `backend/app/apis/data_center/topology.py` | 新增拓扑 API |
| `backend/app/services/data_center/topology_service.py` | 新增拓扑 Service |
| `backend/app/apis/data_center/serializer.py` | 新增序列化器 |
| `frontend/src/pages/DataCenterTopologyPage.jsx` | 新增拓扑页面 |
| `frontend/src/api/dataCenter.js` | 新增 API 调用 |
| `frontend/src/constants/menuConfig.js` | 注册路由 |

---

## 5. 实施顺序

1. **后端模型** — `DataCenterTopology` 模型
2. **后端 Service** — 拓扑关系 CRUD
3. **后端 API** — 接口定义
4. **前端 API** — API 调用封装
5. **前端页面** — 拓扑图展示
6. **路由注册** — 菜单/导航配置
