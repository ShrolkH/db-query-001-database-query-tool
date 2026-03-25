import { apiClient } from './api'
import type {
  QueryRequest,
  QueryResponse,
  NaturalLanguageQueryRequest,
  NaturalLanguageQueryResponse,
  ExportRequest,
  ExportFormat,
} from '../types/query'

export async function executeQuery(
  databaseName: string,
  request: QueryRequest
): Promise<QueryResponse> {
  const response = await apiClient.post<QueryResponse>(
    `/dbs/${databaseName}/query`,
    request
  )
  return response.data
}

export async function generateSql(
  databaseName: string,
  request: NaturalLanguageQueryRequest
): Promise<NaturalLanguageQueryResponse> {
  const response = await apiClient.post<NaturalLanguageQueryResponse>(
    `/dbs/${databaseName}/query/natural`,
    request
  )
  return response.data
}

export async function exportQuery(
  databaseName: string,
  request: ExportRequest
): Promise<Blob> {
  const response = await apiClient.post(
    `/dbs/${databaseName}/query/export`,
    request,
    { responseType: 'blob' }
  )
  return response.data
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}

export function getDefaultFilename(format: ExportFormat): string {
  const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '')
  return `query_result_${timestamp}.${format}`
}
