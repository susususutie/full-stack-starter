# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Flask + React 全栈项目，后端为数据中心管理 Lite 版 API，前端使用 React + Ant Design。

## 技术栈

**后端**: Flask + flask-restx + Flask-SQLAlchemy + SQLite
- **前端**: React 18 + Vite + Ant Design 5 + ahooks + react-router-dom
- **Python 包管理**: uv
- **前端包管理**: pnpm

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
├── api/           # API 请求模块
│   ├── request.js      # 统一封装（fetch + /api 前缀）
│   └── xxxApi.js       # 各模块 API（如 dataCenterApi）
├── components/    # 通用组件
├── constants/     # 常量配置（如菜单）
├── contexts/      # React Context
├── pages/         # 页面组件
└── modules/       # 业务模块组件
```

### API 设计模式

- 后端 Blueprint 使用 `url_prefix="/api"`，所有路径自动加前缀
- 成功响应码 `code: 100000`，通过 `result` 返回数据
- 前端 API 命名导出 `xxxApi`，方法用 RESTful 风格（list/create/update/delete）
- 响应格式：`{"code": 100000, "message": "...", "result": {...}}`

### 前端 API 封装规范

```js
// request.js - 统一封装
export default {
  get: (path, params) => ...,
  post: (path, data) => ...,
  put: (path, data) => ...,
  delete: (path) => ...
};

// xxxApi.js - 模块封装
import request from './request';
export const dataCenterApi = {
  list: (params) => request.get('/data_center', params),
  create: (data) => request.post('/data_center', data),
  // ...
};
```

### 前端布局结构

- `Layout` 组件：左侧固定菜单 + 右侧内容区
- 侧边栏固定定位，菜单内容超出可滚动
- 顶部 Header 粘性定位，可加毛玻璃效果
- 右侧内容区独立滚动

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
- `*.db` 文件不应纳入 git 管理

## Python

遵循 PEP 8 的代码风格，及社区通用规范

- 模块文件名使用单数：如 `constant.py`、`validator.py`、`exception.py`、`response.py`
- 异常命名使用 `Error` 后缀：符合 Python 标准库惯例（`ValueError`、`TypeError` 等）
- 使用**显式导入**，不通过 `__init__.py` 重新导出
