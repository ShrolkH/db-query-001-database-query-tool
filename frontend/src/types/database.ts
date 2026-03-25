export interface DatabaseConnection {
  id: number
  name: string
  url: string
  createdAt: string
  updatedAt: string
}

export interface DatabaseConnectionRequest {
  url: string
}

export interface DatabaseDetail extends DatabaseConnection {
  metadata?: DatabaseMetadata
}

export interface DatabaseMetadata {
  tables: TableInfo[]
  views: TableInfo[]
  extractedAt: string
}

export interface TableInfo {
  schema: string
  name: string
  type: 'table' | 'view'
  columns: ColumnInfo[]
}

export interface ColumnInfo {
  name: string
  dataType: string
  isNullable: boolean
  defaultValue: string | null
  position: number
}
