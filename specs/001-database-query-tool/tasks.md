# Tasks: 数据库查询工具

**Input**: Design documents from `/specs/001-database-query-tool/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/src/`, `frontend/src/`
- Backend uses Python/FastAPI
- Frontend uses TypeScript/React/Refine

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend project structure with directories: backend/src/models/, backend/src/services/, backend/src/api/v1/, backend/src/utils/, backend/tests/
- [x] T002 Initialize Python project using uv with pyproject.toml including dependencies: fastapi, pydantic, sqlglot, psycopg2-binary, openai, uvicorn
- [x] T003 [P] Create frontend project structure with directories: frontend/src/components/, frontend/src/pages/, frontend/src/services/, frontend/src/types/
- [x] T004 [P] Initialize TypeScript/React project with package.json including dependencies: react, @refinedev/core, @refinedev/antd, antd, @monaco-editor/react, axios
- [x] T005 [P] Configure TypeScript strict mode in frontend/tsconfig.json
- [x] T006 [P] Configure mypy type checking in backend/pyproject.toml
- [x] T007 [P] Create data directory for SQLite database storage

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T008 Create SQLite schema initialization script in backend/src/services/storage_service.py with tables: database_connections, database_metadata, query_history
- [x] T009 [P] Implement base Pydantic configuration for camelCase JSON serialization in backend/src/models/common.py
- [x] T010 [P] Setup FastAPI application with CORS middleware in backend/src/main.py
- [x] T011 [P] Create API router structure in backend/src/api/router.py aggregating v1 routes
- [x] T012 [P] Implement error handling middleware and custom exception classes in backend/src/utils/exceptions.py
- [x] T013 [P] Configure environment variables management in backend/src/config.py (OPENAI_API_KEY, DATABASE_PATH)
- [x] T014 [P] Setup Refine data provider configuration in frontend/src/services/api.ts
- [x] T015 [P] Configure TailwindCSS and Ant Design theme in frontend/tailwind.config.js and frontend/src/App.tsx

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - 添加数据库连接 (Priority: P1) 🎯 MVP

**Goal**: 用户可以添加 PostgreSQL 数据库连接 URL，系统验证连接并自动提取元数据

**Independent Test**: 添加有效的数据库 URL，验证连接成功并显示数据库结构

### Implementation for User Story 1

- [x] T016 [P] [US1] Create DatabaseConnection Pydantic model in backend/src/models/database.py with fields: id, name, url, createdAt, updatedAt
- [x] T017 [P] [US1] Create DatabaseConnectionRequest Pydantic model in backend/src/models/database.py
- [x] T018 [P] [US1] Create DatabaseMetadata Pydantic model in backend/src/models/metadata.py with fields: tables, views, extractedAt
- [x] T019 [US1] Implement StorageService.create_connection() in backend/src/services/storage_service.py to store database connection to SQLite
- [x] T020 [US1] Implement StorageService.list_connections() in backend/src/services/storage_service.py to retrieve all connections from SQLite
- [x] T021 [US1] Implement DatabaseService.test_connection() in backend/src/services/database_service.py to validate PostgreSQL connection URL
- [x] T022 [US1] Implement MetadataService.extract_metadata() in backend/src/services/metadata_service.py using information_schema queries
- [x] T023 [US1] Implement MetadataService.format_with_llm() in backend/src/services/metadata_service.py to convert metadata to JSON using OpenAI SDK
- [x] T024 [US1] Implement StorageService.save_metadata() in backend/src/services/storage_service.py to store metadata JSON to SQLite
- [x] T025 [US1] Implement PUT /api/v1/dbs/{name} endpoint in backend/src/api/v1/dbs.py to create database connection and trigger metadata extraction
- [x] T026 [US1] Implement GET /api/v1/dbs endpoint in backend/src/api/v1/dbs.py to list all database connections
- [x] T027 [US1] Add URL format validation and error handling in backend/src/utils/validators.py
- [x] T028 [P] [US1] Create TypeScript types for DatabaseConnection and DatabaseConnectionRequest in frontend/src/types/database.ts
- [x] T029 [P] [US1] Implement database API client methods in frontend/src/services/database.ts: listDatabases(), upsertDatabase()
- [x] T030 [US1] Create DatabaseList component in frontend/src/components/DatabaseList.tsx using Refine useList hook
- [x] T031 [US1] Create database form component in frontend/src/pages/databases/create.tsx for adding new connections
- [x] T032 [US1] Add database connection validation and error display in frontend form components

**Checkpoint**: At this point, users can add database connections and see metadata extraction succeed

---

## Phase 4: User Story 2 - 浏览数据库结构 (Priority: P2)

**Goal**: 用户可以查看数据库的表和视图详细信息，包括列名、数据类型

**Independent Test**: 选择已连接的数据库，查看表列表，点击表查看列信息

### Implementation for User Story 2

- [x] T033 [P] [US2] Create TableInfo and ColumnInfo Pydantic models in backend/src/models/metadata.py
- [x] T034 [US2] Implement GET /api/v1/dbs/{name} endpoint in backend/src/api/v1/dbs.py to return database detail with metadata
- [x] T035 [US2] Implement StorageService.get_metadata() in backend/src/services/storage_service.py to retrieve metadata from SQLite
- [x] T036 [P] [US2] Create TypeScript types for DatabaseMetadata, TableInfo, ColumnInfo in frontend/src/types/metadata.ts
- [x] T037 [P] [US2] Implement getDatabase() API client method in frontend/src/services/database.ts
- [x] T038 [US2] Create MetadataViewer component in frontend/src/components/MetadataViewer.tsx to display tables and views list
- [x] T039 [US2] Add table detail view showing columns, data types, and nullability in frontend/src/components/MetadataViewer.tsx
- [x] T040 [US2] Add visual distinction between tables and views using Ant Design icons in frontend components
- [x] T041 [US2] Implement schema grouping display in frontend/src/components/MetadataViewer.tsx

**Checkpoint**: At this point, users can browse database structure independently from other features

---

## Phase 5: User Story 3 - 执行 SQL 查询 (Priority: P3)

**Goal**: 用户可以输入 SQL SELECT 语句并查看查询结果表格

**Independent Test**: 输入有效的 SELECT 查询，验证结果正确显示；输入非 SELECT 语句验证被拒绝

### Implementation for User Story 3

- [x] T042 [P] [US3] Create QueryRequest and QueryResponse Pydantic models in backend/src/models/query.py
- [x] T043 [P] [US3] Implement SQL parser using sqlglot in backend/src/utils/sql_parser.py with validate_sql() function
- [x] T044 [P] [US3] Implement ensure_limit() function in backend/src/utils/sql_parser.py to add LIMIT 1000 if not present
- [x] T045 [US3] Implement QueryService.execute_query() in backend/src/services/query_service.py to execute SQL on PostgreSQL
- [x] T046 [US3] Implement result formatting to camelCase JSON in backend/src/services/query_service.py
- [x] T047 [US3] Implement POST /api/v1/dbs/{name}/query endpoint in backend/src/api/v1/query.py with SQL validation
- [x] T048 [US3] Add SELECT statement validation and non-SELECT rejection logic in backend/src/utils/sql_parser.py
- [x] T049 [US3] Add query execution time tracking in backend/src/services/query_service.py
- [x] T050 [P] [US3] Create TypeScript types for QueryRequest and QueryResponse in frontend/src/types/query.ts
- [x] T051 [P] [US3] Implement executeQuery() API client method in frontend/src/services/query.ts
- [x] T052 [US3] Create SqlEditor component in frontend/src/components/SqlEditor.tsx using Monaco Editor
- [x] T053 [US3] Configure Monaco Editor with SQL language support and theme in frontend/src/components/SqlEditor.tsx
- [x] T054 [US3] Create ResultTable component in frontend/src/components/ResultTable.tsx using Ant Design Table
- [x] T055 [US3] Implement query execution handling and error display in frontend/src/pages/query/index.tsx
- [x] T056 [US3] Add result scrolling for large datasets in frontend/src/components/ResultTable.tsx
- [x] T057 [US3] Add SQL syntax error message display in frontend query page

**Checkpoint**: At this point, users can execute SQL queries and view results independently

---

## Phase 6: User Story 4 - 自然语言生成 SQL (Priority: P4)

**Goal**: 用户输入自然语言问题，系统生成相应的 SQL 查询供用户审查和执行

**Independent Test**: 输入自然语言问题，验证生成的 SQL 语法正确；执行生成的 SQL 验证结果准确

### Implementation for User Story 4

- [x] T058 [P] [US4] Create NaturalLanguageQueryRequest and NaturalLanguageQueryResponse Pydantic models in backend/src/models/query.py
- [x] T059 [US4] Implement NLService.generate_sql() in backend/src/services/nl_service.py using OpenAI SDK
- [x] T060 [US4] Create prompt template in backend/src/services/nl_service.py combining natural language question with database metadata
- [x] T061 [US4] Implement generated SQL validation using sqlglot in backend/src/services/nl_service.py
- [x] T062 [US4] Implement POST /api/v1/dbs/{name}/query/natural endpoint in backend/src/api/v1/query.py
- [x] T063 [US4] Add error handling for LLM API failures and timeout in backend/src/services/nl_service.py
- [x] T064 [P] [US4] Create TypeScript types for NaturalLanguageQueryRequest and NaturalLanguageQueryResponse in frontend/src/types/query.ts
- [x] T065 [P] [US4] Implement generateSql() API client method in frontend/src/services/query.ts
- [x] T066 [US4] Create NaturalQuery component in frontend/src/components/NaturalQuery.tsx with input form
- [x] T067 [US4] Add generated SQL display with syntax highlighting in frontend/src/components/NaturalQuery.tsx
- [x] T068 [US4] Implement "Execute" button to send generated SQL to query execution in frontend query page
- [x] T069 [US4] Add handling for unclear prompts and LLM error messages in frontend components

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T070 [P] Add database connection deletion functionality with DELETE /api/v1/dbs/{name} endpoint in backend/src/api/v1/dbs.py
- [x] T071 [P] Implement query history tracking in backend/src/services/storage_service.py using query_history table
- [x] T072 [P] Add password masking in stored and displayed database URLs in backend and frontend
- [x] T073 [P] Implement connection timeout handling for long-running metadata extraction in backend
- [x] T074 [P] Add search and filter functionality for databases with many tables in frontend
- [ ] T075 [P] Optimize metadata extraction for databases with 1000+ tables in backend
- [x] T076 [P] Add loading states and progress indicators for all async operations in frontend
- [x] T077 Code cleanup and ensure all code follows Python and TypeScript style guides
- [x] T078 Verify all API responses use camelCase JSON format
- [ ] T079 Run quickstart.md validation scenarios
- [x] T080 Update backend/README.md and frontend/README.md with setup instructions

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Uses metadata from US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Uses database connections from US1 but independently testable
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Uses metadata from US1 and query infrastructure from US3 but independently testable

### Within Each User Story

- Models before services
- Services before API endpoints
- Backend API before frontend API client
- Frontend services before frontend components
- Core implementation before UI polish
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Models within a story marked [P] can run in parallel
- Backend and frontend work for same story can proceed in parallel after API contract is defined
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Backend models can be created in parallel:
Task: "Create DatabaseConnection Pydantic model in backend/src/models/database.py"
Task: "Create DatabaseConnectionRequest Pydantic model in backend/src/models/database.py"
Task: "Create DatabaseMetadata Pydantic model in backend/src/models/metadata.py"

# Frontend types and API client can be created in parallel:
Task: "Create TypeScript types for DatabaseConnection in frontend/src/types/database.ts"
Task: "Implement database API client methods in frontend/src/services/database.ts"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Add a database connection, verify metadata extraction works
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP: Can add databases!)
3. Add User Story 2 → Test independently → Deploy/Demo (Can browse structure!)
4. Add User Story 3 → Test independently → Deploy/Demo (Can execute queries!)
5. Add User Story 4 → Test independently → Deploy/Demo (Can use natural language!)
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Backend + Frontend)
   - Developer B: User Story 2 (Backend + Frontend)
   - Developer C: User Story 3 (Backend + Frontend)
   - Developer D: User Story 4 (Backend + Frontend)
3. Stories complete and integrate independently

---

## Task Summary

- **Total Tasks**: 80 tasks
- **Phase 1 (Setup)**: 7 tasks
- **Phase 2 (Foundational)**: 8 tasks
- **Phase 3 (User Story 1 - P1)**: 17 tasks
- **Phase 4 (User Story 2 - P2)**: 9 tasks
- **Phase 5 (User Story 3 - P3)**: 16 tasks
- **Phase 6 (User Story 4 - P4)**: 12 tasks
- **Phase 7 (Polish)**: 11 tasks

### Tasks per User Story

- **US1 (添加数据库连接)**: 17 tasks - Foundation for entire system
- **US2 (浏览数据库结构)**: 9 tasks - Builds on US1 metadata
- **US3 (执行 SQL 查询)**: 16 tasks - Core query functionality
- **US4 (自然语言生成 SQL)**: 12 tasks - Enhanced UX feature

### Parallel Opportunities

- **Setup Phase**: 5 tasks can run in parallel
- **Foundational Phase**: 7 tasks can run in parallel
- **User Stories**: All 4 stories can be developed in parallel after Foundational phase
- **Within User Stories**: Average 3-5 tasks per story can run in parallel

### Independent Test Criteria

- **US1**: Add database URL → See connection success → View metadata tables list
- **US2**: Select database → Browse tables → Click table → See column details
- **US3**: Enter SELECT query → Execute → See result table
- **US4**: Enter natural language → Generate SQL → Review SQL → Execute

### Suggested MVP Scope

**Minimum viable product**: Complete User Story 1 only
- Users can add PostgreSQL databases
- System extracts and displays metadata
- Foundation for all other features
- Estimated: 32 tasks (Setup + Foundational + US1)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All JSON responses must use camelCase per project constitution
- All backend code requires type annotations (mypy compliance)
- All frontend code requires TypeScript strict mode compliance
