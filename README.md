# full-stack-starter

Flask + React 全栈项目

## 后端: `cd backend`

```bash
# 开发，此时 FLASK_RUN_HOST, FLASK_RUN_PORT, FLASK_DEBUG 等从 .env 中获取
uv run flask run
# 测试
uv run pytest
```

查看在线 api 文档: http://127.0.0.1:5000/api/swagger

## 前端: `cd frontend`

- React 18.3.1
- Ant Design 5.27.0
- Vite ^7.0.0
- `@vitejs/plugin-react-swc` 3.11.0
- pnpm 10.12.1

```bash
pnpm install
pnpm dev
pnpm test
pnpm build
```

默认访问地址为 `http://127.0.0.1:3000`，并代理到后端 `http://127.0.0.1:5000`
