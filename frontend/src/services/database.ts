import { apiClient } from './api'
import type {
  DatabaseConnection,
  DatabaseConnectionRequest,
  DatabaseDetail,
} from '../types/database'

export async function listDatabases(): Promise<DatabaseConnection[]> {
  const response = await apiClient.get<DatabaseConnection[]>('/dbs')
  return response.data
}

export async function getDatabase(name: string): Promise<DatabaseDetail> {
  const response = await apiClient.get<DatabaseDetail>(`/dbs/${name}`)
  return response.data
}

export async function upsertDatabase(
  name: string,
  data: DatabaseConnectionRequest
): Promise<DatabaseConnection> {
  const response = await apiClient.put<DatabaseConnection>(`/dbs/${name}`, data)
  return response.data
}

export async function deleteDatabase(name: string): Promise<void> {
  await apiClient.delete(`/dbs/${name}`)
}
