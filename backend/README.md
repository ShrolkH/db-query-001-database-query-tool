# Database Query Tool - Backend

Python FastAPI 后端服务，提供数据库连接管理、元数据提取、SQL 查询执行和自然语言转 SQL 功能。

## 技术栈

- Python 3.11+
- FastAPI
- Pydantic
- sqlglot (SQL 解析)
- psycopg2 (PostgreSQL 连接)
- OpenAI SDK (自然语言转 SQL)
- SQLite (本地存储)

## 快速开始

### 1. 安装依赖

```bash
# 使用 uv 创建虚拟环境
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
uv pip install -e ".[dev]"
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，设置 OPENAI_API_KEY 等
```

### 3. 启动服务

```bash
uvicorn src.main:app --reload --port 8000
```

访问 http://localhost:8000/docs 查看 API 文档。

## API 端点

### 数据库管理

- `GET /api/v1/dbs` - 获取所有数据库连接
- `GET /api/v1/dbs/{name}` - 获取数据库详情和元数据
- `PUT /api/v1/dbs/{name}` - 添加或更新数据库连接
- `DELETE /api/v1/dbs/{name}` - 删除数据库连接

### 查询

- `POST /api/v1/dbs/{name}/query` - 执行 SQL 查询
- `POST /api/v1/dbs/{name}/query/natural` - 自然语言生成 SQL

## 项目结构

```
backend/
├── src/
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置管理
│   ├── models/              # Pydantic 数据模型
│   ├── services/            # 业务逻辑服务
│   ├── api/                 # API 路由
│   └── utils/               # 工具函数
├── tests/                   # 测试
├── pyproject.toml           # 项目配置
└── .env.example             # 环境变量示例
```

## 开发

### 运行测试

```bash
pytest tests/
```

### 类型检查

```bash
mypy src/
```

### 代码格式化

```bash
ruff format src/ tests/
ruff check src/ tests/ --fix
```
