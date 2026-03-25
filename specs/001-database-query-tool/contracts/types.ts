/**
 * TypeScript 类型定义 - 数据库查询工具
 *
 * 基于 OpenAPI 规范生成
 * 所有字段使用 camelCase 命名约定
 */

// ============================================================================
// Database Models
// ============================================================================

export interface DatabaseConnection {
  id: number;
  name: string;
  url: string;
  createdAt: string; // ISO 8601 date-time
  updatedAt: string; // ISO 8601 date-time
}

export interface DatabaseConnectionRequest {
  url: string;
}

export interface DatabaseDetail extends DatabaseConnection {
  metadata: DatabaseMetadata;
}

// ============================================================================
// Metadata Models
// ============================================================================

export interface DatabaseMetadata {
  tables: TableInfo[];
  views: TableInfo[];
  extractedAt: string; // ISO 8601 date-time
}

export interface TableInfo {
  schema: string;
  name: string;
  type: 'table' | 'view';
  columns: ColumnInfo[];
}

export interface ColumnInfo {
  name: string;
  dataType: string;
  isNullable: boolean;
  defaultValue: string | null;
  position: number;
}

// ============================================================================
// Query Models
// ============================================================================

export interface QueryRequest {
  sql: string;
}

export interface QueryResponse {
  columns: string[];
  rows: QueryResultRow[];
  rowCount: number;
  executionTime: number; // milliseconds
}

export type QueryResultRow = Record<string, unknown>;

// ============================================================================
// Natural Language Query Models
// ============================================================================

export interface NaturalLanguageQueryRequest {
  prompt: string;
}

export interface NaturalLanguageQueryResponse {
  sql: string;
  prompt: string;
}

// ============================================================================
// Error Models
// ============================================================================

export interface ApiError {
  message: string;
  detail?: string;
  code?: string;
}

// ============================================================================
// API Response Types
// ============================================================================

export type ListDatabasesResponse = DatabaseConnection[];
export type GetDatabaseResponse = DatabaseDetail;
export type UpsertDatabaseResponse = DatabaseConnection;
export type ExecuteQueryResponse = QueryResponse;
export type GenerateSqlResponse = NaturalLanguageQueryResponse;

// ============================================================================
// Form Types (for frontend forms)
// ============================================================================

export interface DatabaseConnectionFormData {
  name: string;
  url: string;
}

export interface SqlQueryFormData {
  sql: string;
}

export interface NaturalLanguageQueryFormData {
  prompt: string;
}

// ============================================================================
// Component Props Types
// ============================================================================

export interface DatabaseListProps {
  databases: DatabaseConnection[];
  onSelect: (database: DatabaseConnection) => void;
  onDelete: (name: string) => void;
}

export interface MetadataViewerProps {
  metadata: DatabaseMetadata;
  onTableSelect: (table: TableInfo) => void;
}

export interface SqlEditorProps {
  initialValue?: string;
  onChange: (value: string) => void;
  onExecute: (sql: string) => void;
}

export interface ResultTableProps {
  result: QueryResponse;
  loading?: boolean;
}

export interface NaturalQueryProps {
  onSubmit: (prompt: string) => void;
  onSqlGenerated: (sql: string) => void;
}

// ============================================================================
// API Client Types
// ============================================================================

export interface ApiClientConfig {
  baseUrl: string;
  timeout?: number;
  headers?: Record<string, string>;
}

export interface ApiClient {
  // Database operations
  listDatabases(): Promise<ListDatabasesResponse>;
  getDatabase(name: string): Promise<GetDatabaseResponse>;
  upsertDatabase(name: string, data: DatabaseConnectionRequest): Promise<UpsertDatabaseResponse>;
  deleteDatabase(name: string): Promise<void>;

  // Query operations
  executeQuery(databaseName: string, request: QueryRequest): Promise<ExecuteQueryResponse>;
  generateSql(databaseName: string, request: NaturalLanguageQueryRequest): Promise<GenerateSqlResponse>;
}

// ============================================================================
// State Management Types (for React Context/Redux)
// ============================================================================

export interface AppState {
  databases: DatabaseConnection[];
  selectedDatabase: DatabaseConnection | null;
  currentMetadata: DatabaseMetadata | null;
  queryHistory: QueryHistoryItem[];
  loading: boolean;
  error: ApiError | null;
}

export interface QueryHistoryItem {
  id: string;
  databaseName: string;
  sql: string;
  executedAt: string;
  rowCount: number;
  success: boolean;
}

export type AppAction =
  | { type: 'SET_DATABASES'; payload: DatabaseConnection[] }
  | { type: 'SELECT_DATABASE'; payload: DatabaseConnection }
  | { type: 'SET_METADATA'; payload: DatabaseMetadata }
  | { type: 'ADD_QUERY_HISTORY'; payload: QueryHistoryItem }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_ERROR'; payload: ApiError | null };

// ============================================================================
// Utility Types
// ============================================================================

export type PostgresDataType =
  | 'integer'
  | 'bigint'
  | 'numeric'
  | 'decimal'
  | 'character varying'
  | 'text'
  | 'boolean'
  | 'timestamp'
  | 'date'
  | 'json'
  | 'jsonb'
  | 'uuid';

export type SqlKeyword =
  | 'SELECT'
  | 'FROM'
  | 'WHERE'
  | 'JOIN'
  | 'LEFT JOIN'
  | 'RIGHT JOIN'
  | 'INNER JOIN'
  | 'GROUP BY'
  | 'ORDER BY'
  | 'LIMIT'
  | 'OFFSET';

// ============================================================================
// Validation Schemas (for zod or similar)
// ============================================================================

export interface DatabaseNameValidation {
  pattern: RegExp;
  minLength: number;
  maxLength: number;
}

export interface SqlValidation {
  maxLength: number;
  allowedStatements: string[];
}

export interface PromptValidation {
  minLength: number;
  maxLength: number;
}

// ============================================================================
// Constants
// ============================================================================

export const DATABASE_NAME_PATTERN = /^[a-zA-Z0-9_-]+$/;
export const POSTGRESQL_URL_PATTERN = /^postgresql:\/\/.*/;
export const MAX_SQL_LENGTH = 10000;
export const MAX_PROMPT_LENGTH = 1000;
export const DEFAULT_LIMIT = 1000;
