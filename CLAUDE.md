# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Flask + React 全栈项目，后端为数据中心管理 Lite 版 API，前端使用 React + Ant Design。

## 开发命令

### 同时启动前后端
```bash
make dev
```

### 单独启动后端
```bash
cd backend && FLASK_CONFIG=develop uv run python manage.py run
```

### 单独启动前端
```bash
cd frontend && pnpm dev
```

### 前端构建
```bash
make build-frontend
```

### 后端测试
```bash
cd backend && uv run pytest                    # 运行所有测试
cd backend && uv run pytest tests/unit/services/test_center_service.py::test_func_name  # 运行单个测试
```

### 前端依赖安装
```bash
cd frontend && pnpm install
```

## 技术栈

- **后端**: Flask + flask-restx + Flask-SQLAlchemy + SQLite
- **前端**: React 18 + Vite + Ant Design 5 + ahooks + react-router-dom
- **Python 包管理**: uv
- **前端包管理**: pnpm

## 架构

### 后端结构
```
backend/app/
├── apis/           # REST API 端点（flask-restx）
│   └── data_center/  # 数据中心相关 API
├── models/         # SQLAlchemy 模型
├── services/      # 业务逻辑层
│   └── data_center/
├── common/        # 公共组件（auth, exception, response）
├── extensions/    # Flask 扩展（db）
└── data/          # 静态数据（如中国地区层级数据）
```

### 前端结构
```
frontend/src/
├── api/           # API 请求（与后端 apis 对应）
├── constants/     # 常量配置
└── styles/        # LESS 样式
```

### API 设计模式
- 使用 flask-restx，所有 API 文档在 `/swagger`
- `@require_auth()` 装饰器用于鉴权
- Service 层处理业务逻辑，Model 层处理数据
- `CenterService` 是核心业务类：`app/services/data_center/center_service.py`
- 响应格式统一为 `{"code": 0, "message": "...", "result": {...}}`
- 数据中心支持软删除（`is_deleted` 字段）
- 所有操作记录审计日志（`AuditLog` 模型）

### 数据中心 API 端点
- `GET /api/data_center` - 分页查询
- `POST /api/data_center` - 创建
- `GET /api/data_center/<id>` - 详情
- `PUT /api/data_center/<id>` - 更新
- `DELETE /api/data_center/<id>` - 删除
- `GET /api/data_center/regions` - 地区选项
- `GET /api/data_center/<id>/delete_info` - 删除前检查

### 配置
- `FLASK_CONFIG=develop|testing|production` 控制配置环境
- `backend/config/setting.py` 定义各环境配置
- 默认使用 `develop.db` SQLite 数据库

## python

遵循 PEP 8 的代码风格，及社区通用规范

- 模块文件名使用单数：如 `constant.py`、`validator.py`、`exception.py`、`response.py`
- 异常命名使用 `Error` 后缀：符合 Python 标准库惯例（`ValueError`、`TypeError` 等）
- 使用**显式导入**，不通过 `__init__.py` 重新导出
