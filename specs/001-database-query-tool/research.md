# 研究文档：数据库查询工具

**功能**: 001-database-query-tool
**日期**: 2025-12-23
**目的**: Phase 0 - 技术研究与决策

## 技术决策总结

本文档记录了数据库查询工具的关键技术选型和设计决策。

## 1. SQL 解析器选择

**决策**: 使用 `sqlglot`

**理由**:
- 支持多种 SQL 方言，包括 PostgreSQL
- 纯 Python 实现，易于集成
- 提供 AST（抽象语法树）解析，便于验证和分析 SQL 语句
- 可以检测 SQL 语句类型（SELECT, INSERT, UPDATE 等）
- 支持 SQL 语句格式化和优化
- 活跃维护，文档完善

**替代方案考虑**:
- **sqlparse**: 功能较基础，主要用于格式化，缺乏完整的 AST 解析能力
- **pglast**: PostgreSQL 特定，绑定到 libpg_query，部署复杂度高
- **自定义正则表达式**: 不够健壮，难以处理复杂 SQL 语句

**最佳实践**:
```python
import sqlglot

def validate_sql(sql: str) -> tuple[bool, str]:
    try:
        parsed = sqlglot.parse_one(sql, dialect="postgres")
        # 检查是否为 SELECT 语句
        if not isinstance(parsed, sqlglot.exp.Select):
            return False, "仅支持 SELECT 查询"
        return True, ""
    except Exception as e:
        return False, f"SQL 语法错误: {str(e)}"

def ensure_limit(sql: str, default_limit: int = 1000) -> str:
    parsed = sqlglot.parse_one(sql, dialect="postgres")
    if not parsed.args.get("limit"):
        parsed = parsed.limit(default_limit)
    return parsed.sql(dialect="postgres")
```

## 2. PostgreSQL 元数据提取

**决策**: 使用 PostgreSQL 系统目录查询 + LLM 格式化

**理由**:
- PostgreSQL 提供丰富的系统目录（information_schema, pg_catalog）
- 可以查询表、视图、列、数据类型、约束等完整元数据
- LLM 用于将复杂的系统目录数据转换为结构化 JSON
- 一次提取后可缓存到 SQLite，提高后续访问性能

**元数据提取查询**:
```sql
-- 获取所有表和视图
SELECT
    table_schema,
    table_name,
    table_type
FROM information_schema.tables
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name;

-- 获取表的列信息
SELECT
    column_name,
    data_type,
    is_nullable,
    column_default,
    ordinal_position
FROM information_schema.columns
WHERE table_schema = %s AND table_name = %s
ORDER BY ordinal_position;
```

**LLM 转换流程**:
1. 执行系统目录查询获取原始元数据
2. 将查询结果组织为文本描述
3. 使用 LLM 将其转换为结构化 JSON schema
4. 验证并存储到 SQLite

## 3. SQLite 本地存储设计

**决策**: 使用 SQLite 存储数据库连接和元数据

**理由**:
- 零配置，内嵌数据库，无需独立服务器
- 支持完整的 SQL 功能
- Python 内置 sqlite3 模块
- 性能足够满足小规模数据（10 个数据库连接）
- 事务支持确保数据一致性

**Schema 设计**:
```sql
-- 数据库连接表
CREATE TABLE database_connections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 元数据表
CREATE TABLE database_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    database_id INTEGER NOT NULL,
    metadata_json TEXT NOT NULL,  -- JSON 格式的元数据
    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (database_id) REFERENCES database_connections(id) ON DELETE CASCADE
);

-- 查询历史表（可选）
CREATE TABLE query_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    database_id INTEGER NOT NULL,
    sql_text TEXT NOT NULL,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    row_count INTEGER,
    success BOOLEAN,
    FOREIGN KEY (database_id) REFERENCES database_connections(id) ON DELETE CASCADE
);
```

## 4. OpenAI SDK 集成

**决策**: 使用官方 `openai` Python SDK

**理由**:
- 官方支持，API 稳定
- 支持最新的 GPT 模型
- 简单易用的同步/异步接口
- 内置重试和错误处理

**使用模式**:
```python
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_sql_from_nl(prompt: str, metadata: dict) -> str:
    """从自然语言生成 SQL"""
    system_prompt = f"""
    你是一个 SQL 专家。给定以下数据库结构：
    {json.dumps(metadata, indent=2)}

    请根据用户的自然语言问题生成对应的 PostgreSQL SELECT 查询。
    只返回 SQL 语句，不要包含解释。
    """

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1  # 低温度确保确定性输出
    )

    return response.choices[0].message.content.strip()
```

**最佳实践**:
- 使用环境变量管理 API 密钥
- 设置合理的超时时间（5 秒）
- 实现重试机制处理 API 限流
- 缓存常见查询以减少 API 调用

## 5. FastAPI 架构模式

**决策**: 采用分层架构（Router → Service → Model）

**理由**:
- 清晰的职责分离
- 易于测试和维护
- 符合 Python/FastAPI 最佳实践

**架构层次**:
1. **API 层** (`api/v1/`): 处理 HTTP 请求/响应，参数验证
2. **服务层** (`services/`): 业务逻辑实现
3. **模型层** (`models/`): Pydantic 数据模型定义
4. **工具层** (`utils/`): 通用工具函数

**依赖注入模式**:
```python
from fastapi import Depends
from typing import Annotated

def get_storage_service() -> StorageService:
    return StorageService(db_path="data/app.db")

@router.get("/dbs")
async def list_databases(
    storage: Annotated[StorageService, Depends(get_storage_service)]
):
    return storage.list_databases()
```

## 6. React + Refine 前端架构

**决策**: 使用 Refine 5 + Ant Design

**理由**:
- Refine 提供开箱即用的 CRUD 操作
- 内置数据提供者(data provider)抽象
- 与 Ant Design 完美集成
- 支持 TypeScript，类型安全
- 减少样板代码

**最佳实践**:
```typescript
// 定义数据提供者
import { DataProvider } from "@refinedev/core";

export const dataProvider: DataProvider = {
  getList: async ({ resource }) => {
    const response = await fetch(`/api/v1/${resource}`);
    const data = await response.json();
    return { data, total: data.length };
  },
  // ... 其他方法
};

// 在组件中使用
import { useList } from "@refinedev/core";

function DatabaseList() {
  const { data, isLoading } = useList({ resource: "dbs" });
  // ...
}
```

## 7. Monaco Editor 集成

**决策**: 使用 `@monaco-editor/react`

**理由**:
- VS Code 同款编辑器
- 内置 SQL 语法高亮
- 支持自动补全
- 可定制性强

**集成示例**:
```typescript
import Editor from '@monaco-editor/react';

function SqlEditor({ value, onChange }) {
  return (
    <Editor
      height="400px"
      language="sql"
      theme="vs-dark"
      value={value}
      onChange={onChange}
      options={{
        minimap: { enabled: false },
        fontSize: 14,
      }}
    />
  );
}
```

## 8. camelCase 转换策略

**决策**: Pydantic 别名配置

**理由**:
- 自动处理 snake_case ↔ camelCase 转换
- 符合章程要求
- 无需手动转换

**实现**:
```python
from pydantic import BaseModel, ConfigDict, Field

class DatabaseResponse(BaseModel):
    model_config = ConfigDict(
        alias_generator=lambda field_name: ''.join(
            word.capitalize() if i > 0 else word
            for i, word in enumerate(field_name.split('_'))
        ),
        populate_by_name=True
    )

    database_name: str
    created_at: datetime
    # JSON 中将显示为: databaseName, createdAt
```

## 研究完成总结

所有技术选型已明确，无 NEEDS CLARIFICATION 项。所有决策符合项目章程要求，准备进入 Phase 1 设计阶段。
