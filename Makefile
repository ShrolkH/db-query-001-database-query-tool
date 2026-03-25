# Database Query Tool - Makefile
# 使用方法: make <target>

.PHONY: help install install-backend install-frontend dev dev-backend dev-frontend stop stop-backend stop-frontend build test test-backend test-frontend lint lint-backend lint-frontend format clean

# 默认目标
help:
	@echo "Database Query Tool - 可用命令:"
	@echo ""
	@echo "  安装:"
	@echo "    make install          - 安装所有依赖"
	@echo "    make install-backend  - 安装后端依赖"
	@echo "    make install-frontend - 安装前端依赖"
	@echo ""
	@echo "  开发:"
	@echo "    make dev              - 启动所有开发服务器"
	@echo "    make dev-backend      - 启动后端开发服务器"
	@echo "    make dev-frontend     - 启动前端开发服务器"
	@echo "    make stop             - 关停所有开发服务器"
	@echo "    make stop-backend     - 关停后端服务器 (端口 8000)"
	@echo "    make stop-frontend    - 关停前端服务器 (端口 5173)"
	@echo ""
	@echo "  构建:"
	@echo "    make build            - 构建所有项目"
	@echo "    make build-frontend   - 构建前端"
	@echo ""
	@echo "  测试:"
	@echo "    make test             - 运行所有测试"
	@echo "    make test-backend     - 运行后端测试"
	@echo "    make test-frontend    - 运行前端测试"
	@echo ""
	@echo "  代码质量:"
	@echo "    make lint             - 运行所有 lint 检查"
	@echo "    make lint-backend     - 运行后端 lint 检查"
	@echo "    make lint-frontend    - 运行前端 lint 检查"
	@echo "    make format           - 格式化所有代码"
	@echo "    make typecheck        - 运行类型检查"
	@echo ""
	@echo "  其他:"
	@echo "    make clean            - 清理构建产物"
	@echo "    make init-db          - 初始化数据库"
	@echo "    make docker-db        - 启动测试 PostgreSQL 容器"

# ============================================================================
# 安装
# ============================================================================

install: install-backend install-frontend
	@echo "✅ 所有依赖安装完成"

install-backend:
	@echo "📦 安装后端依赖..."
	cd backend && uv venv && . .venv/bin/activate && uv pip install -e ".[dev]"
	@echo "✅ 后端依赖安装完成"

install-frontend:
	@echo "📦 安装前端依赖..."
	cd frontend && npm install
	@echo "✅ 前端依赖安装完成"

# ============================================================================
# 开发服务器
# ============================================================================

dev:
	@echo "🚀 启动开发服务器..."
	@echo "后端: http://localhost:8000"
	@echo "前端: http://localhost:5173"
	@echo "API 文档: http://localhost:8000/docs"
	@make -j2 dev-backend dev-frontend

dev-backend:
	@echo "🐍 启动后端服务器..."
	cd backend && . .venv/bin/activate && uvicorn src.main:app --reload --port 8000

dev-frontend:
	@echo "⚛️  启动前端服务器..."
	cd frontend && npm run dev

# ============================================================================
# 关停服务器
# ============================================================================

stop: stop-backend stop-frontend
	@echo "✅ 所有服务器已关停"

stop-backend:
	@echo "🛑 关停后端服务器 (端口 8000)..."
	@PID=$$(lsof -ti :8000); \
	if [ -n "$$PID" ]; then \
		kill -9 $$PID 2>/dev/null && echo "✅ 后端服务器已关停 (PID: $$PID)"; \
	else \
		echo "ℹ️  后端服务器未运行"; \
	fi

stop-frontend:
	@echo "🛑 关停前端服务器 (端口 5173)..."
	@PID=$$(lsof -ti :5173); \
	if [ -n "$$PID" ]; then \
		kill -9 $$PID 2>/dev/null && echo "✅ 前端服务器已关停 (PID: $$PID)"; \
	else \
		echo "ℹ️  前端服务器未运行"; \
	fi

# ============================================================================
# 构建
# ============================================================================

build: build-frontend
	@echo "✅ 构建完成"

build-frontend:
	@echo "🔨 构建前端..."
	cd frontend && npm run build

# ============================================================================
# 测试
# ============================================================================

test: test-backend test-frontend
	@echo "✅ 所有测试完成"

test-backend:
	@echo "🧪 运行后端测试..."
	cd backend && . .venv/bin/activate && pytest tests/ -v

test-frontend:
	@echo "🧪 运行前端测试..."
	cd frontend && npm run test -- --run

# ============================================================================
# 代码质量
# ============================================================================

lint: lint-backend lint-frontend
	@echo "✅ Lint 检查完成"

lint-backend:
	@echo "🔍 检查后端代码..."
	cd backend && . .venv/bin/activate && ruff check src/ tests/

lint-frontend:
	@echo "🔍 检查前端代码..."
	cd frontend && npm run lint

format: format-backend format-frontend
	@echo "✅ 代码格式化完成"

format-backend:
	@echo "✨ 格式化后端代码..."
	cd backend && . .venv/bin/activate && ruff format src/ tests/ && ruff check src/ tests/ --fix

format-frontend:
	@echo "✨ 格式化前端代码..."
	cd frontend && npm run format

typecheck: typecheck-backend typecheck-frontend
	@echo "✅ 类型检查完成"

typecheck-backend:
	@echo "🔬 后端类型检查..."
	cd backend && . .venv/bin/activate && mypy src/

typecheck-frontend:
	@echo "🔬 前端类型检查..."
	cd frontend && npx tsc --noEmit

# ============================================================================
# 数据库
# ============================================================================

init-db:
	@echo "🗄️  初始化数据库..."
	mkdir -p data
	@echo "✅ 数据目录已创建，数据库将在首次运行时自动初始化"

docker-db:
	@echo "🐳 启动 PostgreSQL 测试容器..."
	docker run -d \
		--name db-query-test-postgres \
		-e POSTGRES_PASSWORD=postgres \
		-e POSTGRES_DB=testdb \
		-p 5432:5432 \
		postgres:16
	@echo "✅ PostgreSQL 容器已启动"
	@echo "连接地址: postgresql://postgres:postgres@localhost:5432/testdb"

docker-db-stop:
	@echo "🛑 停止 PostgreSQL 测试容器..."
	docker stop db-query-test-postgres || true
	docker rm db-query-test-postgres || true
	@echo "✅ PostgreSQL 容器已停止"

# ============================================================================
# 清理
# ============================================================================

clean:
	@echo "🧹 清理构建产物..."
	rm -rf backend/.venv
	rm -rf backend/__pycache__
	rm -rf backend/src/__pycache__
	rm -rf backend/.pytest_cache
	rm -rf backend/.mypy_cache
	rm -rf backend/.ruff_cache
	rm -rf frontend/node_modules
	rm -rf frontend/dist
	rm -rf data/*.db
	@echo "✅ 清理完成"

clean-db:
	@echo "🗑️  清理数据库..."
	rm -rf data/*.db
	@echo "✅ 数据库已清理"
