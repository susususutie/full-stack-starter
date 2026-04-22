# AIDRX Mini Frontend

技术栈版本对齐 `~/aidrx`：

- React 18.3.1
- Ant Design 5.27.0
- Vite ^7.0.0
- `@vitejs/plugin-react-swc` 3.11.0
- pnpm 10.12.1

## 开发启动

```bash
pnpm install
pnpm dev
```

默认访问地址为 `http://127.0.0.1:3000`，并代理到后端 `http://127.0.0.1:5000`。如需调整：

```bash
VITE_PROXY_TARGET=http://127.0.0.1:5000 pnpm dev
```

后端启动：

```bash
cd ../backend
FLASK_CONFIG=develop uv run python manage.py run
```
