export interface QueryRequest {
  sql: string
}

export interface QueryResponse {
  columns: string[]
  rows: Record<string, unknown>[]
  rowCount: number
  executionTime: number
}

export interface NaturalLanguageQueryRequest {
  prompt: string
}

export interface NaturalLanguageQueryResponse {
  sql: string
  prompt: string
}

export type ExportFormat = 'csv' | 'json'

export interface ExportRequest {
  sql: string
  format: ExportFormat
  filename?: string
}
