# 快速入门：数据库查询工具

**功能**: 001-database-query-tool
**日期**: 2025-12-23
**目的**: Phase 1 - 开发快速入门指南

## 概述

本文档提供数据库查询工具的开发快速入门指南，帮助开发人员快速搭建开发环境并开始开发。

## 前置要求

### 必需工具

- **Python**: 3.11 或更高版本
- **uv**: Python 包管理器（`curl -LsSf https://astral.sh/uv/install.sh | sh`）
- **Node.js**: 18.0 或更高版本
- **npm/yarn/pnpm**: 任意一个包管理器
- **PostgreSQL**: 13 或更高版本（用于测试）

### 可选工具

- **Docker**: 用于运行测试数据库
- **VS Code**: 推荐 IDE
- **Postman/Bruno**: API 测试工具

## 项目设置

### 1. 克隆仓库

```bash
cd db-query
git checkout 001-database-query-tool
```

### 2. 后端设置

```bash
cd backend

# 使用 uv 创建虚拟环境并安装依赖
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
uv pip install -e ".[dev]"

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 OPENAI_API_KEY 等
```

**pyproject.toml 示例**:
```toml
[project]
name = "db-query-backend"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.104.0",
    "pydantic>=2.5.0",
    "sqlglot>=20.0.0",
    "psycopg2-binary>=2.9.9",
    "openai>=1.6.0",
    "uvicorn[standard]>=0.24.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "mypy>=1.7.0",
    "ruff>=0.1.0",
]
```

### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install
# 或
pnpm install

# 配置环境变量
cp .env.example .env.local
# 编辑 .env.local，设置 VITE_API_BASE_URL=http://localhost:8000
```

**package.json 示例**:
```json
{
  "name": "db-query-frontend",
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "test": "vitest"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@refinedev/core": "^5.0.0",
    "@refinedev/antd": "^5.0.0",
    "antd": "^5.11.0",
    "@monaco-editor/react": "^4.6.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "vitest": "^1.0.0",
    "tailwindcss": "^3.3.0"
  }
}
```

### 4. 数据库设置

```bash
# 创建数据目录
mkdir -p data

# SQLite 数据库会在首次运行时自动创建

# （可选）使用 Docker 启动测试 PostgreSQL 数据库
docker run -d \
  --name test-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15
```

## 开发工作流

### 启动开发服务器

**终端 1 - 后端**:
```bash
cd backend
source .venv/bin/activate
uvicorn src.main:app --reload --port 8000
```

**终端 2 - 前端**:
```bash
cd frontend
npm run dev
```

访问:
- 前端: http://localhost:5173
- 后端 API 文档: http://localhost:8000/docs

### 运行测试

**后端测试**:
```bash
cd backend
pytest tests/
mypy src/
```

**前端测试**:
```bash
cd frontend
npm run test
tsc --noEmit  # 类型检查
```

### 代码格式化

**后端**:
```bash
cd backend
ruff format src/ tests/
ruff check src/ tests/ --fix
```

**前端**:
```bash
cd frontend
npm run format  # 使用 prettier
npm run lint    # 使用 eslint
```

## 核心开发任务

### 任务 1: 实现数据库连接管理

**文件**:
- `backend/src/models/database.py`
- `backend/src/services/database_service.py`
- `backend/src/api/v1/dbs.py`

**步骤**:
1. 定义 Pydantic 模型（DatabaseConnection, DatabaseConnectionRequest）
2. 实现 StorageService 用于 SQLite 操作
3. 实现 DatabaseService 用于 PostgreSQL 连接测试
4. 创建 FastAPI 路由处理 PUT /api/v1/dbs/{name}

**测试**:
```python
import pytest
from fastapi.testclient import TestClient

def test_create_database_connection(client: TestClient):
    response = client.put("/api/v1/dbs/test-db", json={
        "url": "postgresql://user:pass@localhost:5432/testdb"
    })
    assert response.status_code == 201
    assert response.json()["name"] == "test-db"
```

### 任务 2: 实现元数据提取

**文件**:
- `backend/src/models/metadata.py`
- `backend/src/services/metadata_service.py`

**步骤**:
1. 编写 PostgreSQL 系统目录查询
2. 实现元数据提取逻辑
3. 集成 LLM 进行 JSON 格式化
4. 存储元数据到 SQLite

### 任务 3: 实现 SQL 查询执行

**文件**:
- `backend/src/utils/sql_parser.py`
- `backend/src/services/query_service.py`
- `backend/src/api/v1/query.py`

**步骤**:
1. 使用 sqlglot 实现 SQL 解析和验证
2. 实现 LIMIT 自动添加逻辑
3. 执行查询并格式化结果为 camelCase JSON
4. 创建 POST /api/v1/dbs/{name}/query 路由

### 任务 4: 实现自然语言转 SQL

**文件**:
- `backend/src/services/nl_service.py`

**步骤**:
1. 集成 OpenAI SDK
2. 构建包含元数据的 prompt
3. 调用 LLM 生成 SQL
4. 验证生成的 SQL

### 任务 5: 实现前端组件

**文件**:
- `frontend/src/components/DatabaseList.tsx`
- `frontend/src/components/SqlEditor.tsx`
- `frontend/src/components/ResultTable.tsx`

**步骤**:
1. 配置 Refine data provider
2. 实现数据库列表组件
3. 集成 Monaco Editor
4. 实现查询结果表格

## API 测试示例

### 添加数据库连接

```bash
curl -X PUT http://localhost:8000/api/v1/dbs/my-db \
  -H "Content-Type: application/json" \
  -d '{"url": "postgresql://postgres:postgres@localhost:5432/postgres"}'
```

### 获取数据库元数据

```bash
curl http://localhost:8000/api/v1/dbs/my-db
```

### 执行 SQL 查询

```bash
curl -X POST http://localhost:8000/api/v1/dbs/my-db/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM users"}'
```

### 自然语言生成 SQL

```bash
curl -X POST http://localhost:8000/api/v1/dbs/my-db/query/natural \
  -H "Content-Type: application/json" \
  -d '{"prompt": "查询所有活跃用户的邮箱"}'
```

## 调试技巧

### 后端调试

**使用 VS Code 调试器**:

`.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": ["src.main:app", "--reload"],
      "cwd": "${workspaceFolder}/backend"
    }
  ]
}
```

**查看 SQL 日志**:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 前端调试

**使用 React DevTools**:
- 安装 Chrome 扩展
- 检查组件状态和 props

**查看网络请求**:
- 使用浏览器开发者工具 Network 标签
- 检查 API 请求和响应

## 常见问题

### 1. PostgreSQL 连接失败

**原因**: 网络、认证或权限问题

**解决**:
```bash
# 检查 PostgreSQL 是否运行
docker ps  # 如果使用 Docker

# 测试连接
psql -h localhost -U postgres -d postgres
```

### 2. LLM API 调用失败

**原因**: API 密钥无效或网络问题

**解决**:
```bash
# 检查环境变量
echo $OPENAI_API_KEY

# 测试 API
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

### 3. 前端 CORS 错误

**原因**: FastAPI 未配置 CORS

**解决**:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 下一步

完成快速入门后，参考以下文档继续开发：

1. [data-model.md](./data-model.md) - 详细数据模型定义
2. [contracts/openapi.yaml](./contracts/openapi.yaml) - 完整 API 规范
3. [research.md](./research.md) - 技术选型和最佳实践
4. [tasks.md](./tasks.md) - 详细任务分解（由 /speckit.tasks 生成）

## 获取帮助

- 查看项目文档: `specs/001-database-query-tool/`
- API 文档: http://localhost:8000/docs
- 提交 issue 或咨询团队成员
