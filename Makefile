.PHONY: dev dev-backend dev-frontend build-frontend

# ctrl + c 无法终止后端服务
# 因为后端命令用了 & 放到后台运行。Ctrl+C 只终止前台进程（前端），后台进程（Flask）不受影响
# dev:
# 	cd backend && uv run flask --app manage:app run &
# 	cd frontend && pnpm dev

# 先用 & 把 Flask 放到后台运行，立即返回。$$! 能拿到最近一个后台进程的 PID，存入变量 FLASK_PID
# trap 设置三个触发条件，触发时执行 kill $$FLASK_PID，杀掉 Flask 进程。
dev:
			@bash -c '\
			cd backend && uv run flask --app manage:app run & \
			FLASK_PID=$$!; \
			trap "kill $$FLASK_PID 2>/dev/null" EXIT INT TERM; \
			cd frontend && pnpm dev'

dev-backend:
	cd backend && uv run flask --app manage:app run

dev-frontend:
	cd frontend && pnpm dev

build-frontend:
	cd frontend && pnpm build
