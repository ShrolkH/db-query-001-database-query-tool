# 实施计划：数据库查询工具

**分支**: `001-database-query-tool` | **日期**: 2025-12-23 | **规范**: [spec.md](./spec.md)
**输入**: 功能规范来自 `/specs/001-database-query-tool/spec.md`

**注意**: 此模板由 `/speckit.plan` 命令填写。执行工作流程见 `.specify/templates/commands/plan.md`。

## 摘要

数据库查询工具允许用户添加 PostgreSQL 数据库连接，自动提取并显示数据库元数据（表、视图、列信息），支持用户通过 SQL 查询和自然语言生成 SQL 查询来获取数据。技术方案采用 Python/FastAPI 后端配合 React/Refine 前端，使用 SQLite 存储连接信息和元数据，通过 sqlglot 进行 SQL 解析验证，集成 OpenAI SDK 实现自然语言转 SQL 功能。

## 技术上下文

**语言/版本**:
- 后端：Python 3.11+ (使用 uv 包管理)
- 前端：TypeScript 5.0+ (strict mode)

**主要依赖**:
- 后端：FastAPI, Pydantic, sqlglot, psycopg2, openai (SDK), SQLite
- 前端：React 18, Refine 5, TailwindCSS, Ant Design, Monaco Editor

**存储**:
- SQLite（本地存储数据库连接信息和元数据）
- PostgreSQL（目标查询数据库，用户提供）

**测试**:
- 后端：pytest + mypy/pyright（类型检查）
- 前端：Vitest + TypeScript compiler

**目标平台**:
- 后端：Web 服务器（Linux/macOS/Windows）
- 前端：现代浏览器（Chrome, Firefox, Safari, Edge）

**项目类型**: Web 应用（前后端分离）

**性能目标**:
- API 响应时间：90% 请求 < 200ms（不含数据库查询时间）
- 元数据提取：100 表数据库 < 10 秒
- SQL 查询执行：取决于目标数据库性能
- 自然语言转 SQL：< 5 秒（包含 LLM 调用）

**约束**:
- 查询结果自动限制为 1000 行（如无 LIMIT 子句）
- 仅支持 SELECT 查询，拒绝修改性语句
- SQLite 用于本地存储，性能需满足 < 10 个数据库连接的管理需求

**规模/范围**:
- 支持至少 10 个数据库连接
- 每个数据库支持 1000+ 表的元数据管理
- 前端支持显示至少 1000 行查询结果

## 章程检查

*关卡：必须在 Phase 0 研究前通过。Phase 1 设计后重新检查。*

### 一、人体工程学 Python 后端
✅ **通过** - 后端使用 Python 与 FastAPI，遵循 Pythonic 约定和清晰代码风格

### 二、TypeScript 前端
✅ **通过** - 前端使用 TypeScript strict mode，确保完整类型覆盖

### 三、严格的类型标注（不可协商）
✅ **通过** - 计划包含：
- 后端：mypy/pyright 类型检查，Pydantic 模型提供运行时类型验证
- 前端：TypeScript strict mode 启用，TypeScript compiler 零错误要求

### 四、Pydantic 数据模型
✅ **通过** - 明确使用 Pydantic 定义所有 API 请求/响应模型

### 五、camelCase JSON 约定
✅ **通过** - Pydantic 将配置别名以确保所有 JSON 响应使用 camelCase

### 六、无身份验证要求
✅ **通过** - 系统设计为公开访问，无认证/授权功能

**章程检查结果**: ✅ 所有原则符合，无违规项需要记录

## 项目结构

### 文档（此功能）

```text
specs/001-database-query-tool/
├── spec.md              # 功能规范
├── plan.md              # 此文件（/speckit.plan 命令输出）
├── research.md          # Phase 0 输出（/speckit.plan 命令）
├── data-model.md        # Phase 1 输出（/speckit.plan 命令）
├── quickstart.md        # Phase 1 输出（/speckit.plan 命令）
├── contracts/           # Phase 1 输出（/speckit.plan 命令）
│   ├── openapi.yaml     # OpenAPI 规范
│   └── types.ts         # TypeScript 类型定义
├── checklists/          # 质量检查清单
│   └── requirements.md  # 需求检查清单
└── tasks.md             # Phase 2 输出（/speckit.tasks 命令 - 不由 /speckit.plan 创建）
```

### 源代码（仓库根目录）

```text
backend/
├── src/
│   ├── main.py                 # FastAPI 应用入口
│   ├── models/                 # Pydantic 数据模型
│   │   ├── database.py         # 数据库连接模型
│   │   ├── metadata.py         # 元数据模型
│   │   ├── query.py            # 查询请求/响应模型
│   │   └── common.py           # 通用模型
│   ├── services/               # 业务逻辑服务
│   │   ├── database_service.py # 数据库连接管理
│   │   ├── metadata_service.py # 元数据提取与存储
│   │   ├── query_service.py    # SQL 查询执行
│   │   ├── nl_service.py       # 自然语言转 SQL
│   │   └── storage_service.py  # SQLite 本地存储
│   ├── api/                    # API 路由
│   │   ├── v1/
│   │   │   ├── dbs.py          # 数据库管理端点
│   │   │   └── query.py        # 查询端点
│   │   └── router.py           # 路由聚合
│   ├── utils/                  # 工具函数
│   │   ├── sql_parser.py       # sqlglot SQL 解析
│   │   └── validators.py       # 验证器
│   └── config.py               # 配置管理
├── tests/
│   ├── unit/                   # 单元测试
│   ├── integration/            # 集成测试
│   └── conftest.py             # pytest 配置
├── pyproject.toml              # uv 项目配置
└── README.md

frontend/
├── src/
│   ├── App.tsx                 # 主应用组件
│   ├── main.tsx                # 应用入口
│   ├── components/             # React 组件
│   │   ├── DatabaseList.tsx    # 数据库列表
│   │   ├── MetadataViewer.tsx  # 元数据浏览器
│   │   ├── SqlEditor.tsx       # SQL 编辑器（Monaco）
│   │   ├── NaturalQuery.tsx    # 自然语言查询
│   │   └── ResultTable.tsx     # 查询结果表格
│   ├── pages/                  # Refine 页面
│   │   ├── databases/          # 数据库管理页面
│   │   └── query/              # 查询页面
│   ├── services/               # API 客户端
│   │   ├── api.ts              # API 基础配置
│   │   ├── database.ts         # 数据库 API
│   │   └── query.ts            # 查询 API
│   ├── types/                  # TypeScript 类型
│   │   ├── database.ts
│   │   ├── metadata.ts
│   │   └── query.ts
│   └── utils/                  # 工具函数
├── tests/                      # Vitest 测试
├── package.json
├── tsconfig.json               # TypeScript 配置（strict mode）
├── tailwind.config.js
└── README.md

data/                           # 本地数据存储
└── app.db                      # SQLite 数据库

.specify/                       # Spec-kit 配置
.claude/                        # Claude Code 配置
```

**结构决策**: 采用 Web 应用（前后端分离）结构。后端使用 FastAPI 提供 RESTful API，前端使用 React+Refine 构建 SPA。SQLite 数据库用于本地存储数据库连接信息和元数据缓存。

## 复杂度追踪

> **仅在章程检查有需要证明的违规项时填写**

无违规项 - 所有设计决策符合项目章程。
