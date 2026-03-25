# 数据模型：数据库查询工具

**功能**: 001-database-query-tool
**日期**: 2025-12-23
**目的**: Phase 1 - 数据模型定义

## 实体概述

系统包含以下核心实体：

1. **DatabaseConnection** - 数据库连接信息
2. **DatabaseMetadata** - 数据库元数据
3. **QueryRequest** - 查询请求
4. **QueryResponse** - 查询响应
5. **NaturalLanguageQuery** - 自然语言查询
6. **QueryHistory** - 查询历史（可选）

## 实体详细定义

### 1. DatabaseConnection（数据库连接）

**描述**: 表示用户添加的 PostgreSQL 数据库连接

**字段**:
- `id`: 整数，主键，自动递增
- `name`: 字符串，数据库连接名称，唯一，必填
- `url`: 字符串，PostgreSQL 连接 URL，必填
- `createdAt`: 时间戳，创建时间，自动生成
- `updatedAt`: 时间戳，更新时间，自动生成

**验证规则**:
- `name`: 1-100 字符，仅允许字母、数字、下划线、连字符
- `url`: 必须符合 PostgreSQL URL 格式: `postgresql://[user[:password]@][host][:port][/dbname]`

**状态转换**:
1. 创建时：验证 URL 格式
2. 首次连接：尝试连接并提取元数据
3. 连接成功：存储连接信息，触发元数据提取
4. 连接失败：返回错误，不存储

**关系**:
- 一对一关系到 `DatabaseMetadata`（一个连接对应一份元数据）
- 一对多关系到 `QueryHistory`（一个连接对应多条查询历史）

### 2. DatabaseMetadata（数据库元数据）

**描述**: 从 PostgreSQL 数据库提取的结构信息

**字段**:
- `id`: 整数，主键，自动递增
- `databaseId`: 整数，外键引用 `DatabaseConnection.id`
- `tables`: JSON 对象数组，表信息
- `views`: JSON 对象数组，视图信息
- `extractedAt`: 时间戳，元数据提取时间

**JSON 结构（tables/views）**:
```json
{
  "tables": [
    {
      "schema": "public",
      "name": "users",
      "type": "table",
      "columns": [
        {
          "name": "id",
          "dataType": "integer",
          "isNullable": false,
          "defaultValue": "nextval('users_id_seq'::regclass)",
          "position": 1
        },
        {
          "name": "email",
          "dataType": "character varying(255)",
          "isNullable": false,
          "defaultValue": null,
          "position": 2
        }
      ]
    }
  ],
  "views": [
    {
      "schema": "public",
      "name": "active_users",
      "type": "view",
      "columns": [...]
    }
  ]
}
```

**验证规则**:
- `metadataJson`: 必须是有效的 JSON
- `extractedAt`: 必须是有效的时间戳

**关系**:
- 多对一关系到 `DatabaseConnection`

### 3. QueryRequest（查询请求）

**描述**: 用户提交的 SQL 查询请求

**字段**:
- `sql`: 字符串，SQL 查询语句，必填

**验证规则**:
- `sql`: 非空字符串，最大长度 10000 字符
- 必须通过 sqlglot 解析验证
- 必须是 SELECT 语句
- 如果不包含 LIMIT，自动添加 LIMIT 1000

**处理流程**:
1. 接收 SQL 字符串
2. 使用 sqlglot 解析和验证
3. 检查是否为 SELECT 语句
4. 检查是否包含 LIMIT，如无则添加
5. 执行查询
6. 返回 QueryResponse

### 4. QueryResponse（查询响应）

**描述**: SQL 查询执行结果

**字段**:
- `columns`: 字符串数组，列名
- `rows`: JSON 对象数组，查询结果行
- `rowCount`: 整数，返回的行数
- `executionTime`: 浮点数，执行时间（毫秒）

**JSON 结构**:
```json
{
  "columns": ["id", "email", "createdAt"],
  "rows": [
    {
      "id": 1,
      "email": "user@example.com",
      "createdAt": "2025-01-01T00:00:00Z"
    },
    {
      "id": 2,
      "email": "admin@example.com",
      "createdAt": "2025-01-02T00:00:00Z"
    }
  ],
  "rowCount": 2,
  "executionTime": 45.3
}
```

**验证规则**:
- `columns`: 非空数组
- `rows`: 数组，每个元素是对象
- `rowCount`: 等于 rows.length
- `executionTime`: 非负数

### 5. NaturalLanguageQuery（自然语言查询）

**描述**: 用户的自然语言问题和生成的 SQL

**字段**:
- `prompt`: 字符串，用户的自然语言问题，必填
- `generatedSql`: 字符串，LLM 生成的 SQL 语句，系统填充
- `createdAt`: 时间戳，创建时间

**验证规则**:
- `prompt`: 非空字符串，1-1000 字符
- `generatedSql`: 系统生成后必须通过 sqlglot 验证

**处理流程**:
1. 接收自然语言问题
2. 获取数据库元数据
3. 调用 LLM API（OpenAI）生成 SQL
4. 使用 sqlglot 验证生成的 SQL
5. 如果验证失败，返回错误
6. 如果验证成功，返回 SQL（不自动执行）

### 6. QueryHistory（查询历史）

**描述**: 记录用户执行的查询历史（可选功能）

**字段**:
- `id`: 整数，主键，自动递增
- `databaseId`: 整数，外键引用 `DatabaseConnection.id`
- `sqlText`: 字符串，执行的 SQL 语句
- `executedAt`: 时间戳，执行时间
- `rowCount`: 整数，返回的行数
- `success`: 布尔值，是否成功执行

**验证规则**:
- `sqlText`: 非空字符串
- `rowCount`: 非负整数
- `success`: 布尔值

**关系**:
- 多对一关系到 `DatabaseConnection`

## 类型映射

### PostgreSQL → JSON → TypeScript

| PostgreSQL 类型 | JSON 类型 | TypeScript 类型 |
|----------------|----------|----------------|
| integer, bigint | number | number |
| numeric, decimal | number/string | number/string |
| character varying, text | string | string |
| boolean | boolean | boolean |
| timestamp, date | string (ISO 8601) | string/Date |
| json, jsonb | object/array | object/array |
| uuid | string | string |
| NULL | null | null/undefined |

## 数据流图

```
用户添加数据库
  ↓
[POST /api/v1/dbs/{name}]
  ↓
验证 URL → 连接测试 → 存储到 SQLite
  ↓
触发元数据提取
  ↓
查询 PostgreSQL 系统目录 → LLM 转换 JSON → 存储到 SQLite
  ↓
返回连接信息

用户执行 SQL 查询
  ↓
[POST /api/v1/dbs/{name}/query]
  ↓
sqlglot 解析 → 验证 SELECT → 添加 LIMIT → 执行查询
  ↓
格式化结果为 JSON (camelCase) → 返回

用户自然语言查询
  ↓
[POST /api/v1/dbs/{name}/query/natural]
  ↓
获取元数据 → 调用 LLM API → 生成 SQL → sqlglot 验证
  ↓
返回生成的 SQL（供用户审查和执行）
```

## 数据持久化

### SQLite Schema

```sql
CREATE TABLE database_connections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE database_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    database_id INTEGER NOT NULL,
    metadata_json TEXT NOT NULL,
    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (database_id) REFERENCES database_connections(id) ON DELETE CASCADE
);

CREATE TABLE query_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    database_id INTEGER NOT NULL,
    sql_text TEXT NOT NULL,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    row_count INTEGER,
    success BOOLEAN,
    FOREIGN KEY (database_id) REFERENCES database_connections(id) ON DELETE CASCADE
);

CREATE INDEX idx_query_history_database_id ON query_history(database_id);
CREATE INDEX idx_query_history_executed_at ON query_history(executed_at DESC);
```

## 数据模型总结

所有实体定义完成，字段类型明确，验证规则清晰，关系定义完整。准备进入 API 契约设计阶段。
