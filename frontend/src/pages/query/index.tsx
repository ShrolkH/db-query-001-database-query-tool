import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Select, Button, Tabs, Spin, message } from 'antd'
import { PlayCircleOutlined, ArrowLeftOutlined } from '@ant-design/icons'
import { SqlEditor } from '../../components/SqlEditor'
import { ResultTable } from '../../components/ResultTable'
import { MetadataViewer } from '../../components/MetadataViewer'
import { NaturalQuery } from '../../components/NaturalQuery'
import { listDatabases, getDatabase } from '../../services/database'
import { executeQuery, exportQuery, downloadBlob, getDefaultFilename } from '../../services/query'
import type { DatabaseConnection, DatabaseDetail } from '../../types/database'
import type { QueryResponse, ExportFormat } from '../../types/query'

export function QueryPage() {
  const { id: paramName } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const [databases, setDatabases] = useState<DatabaseConnection[]>([])
  const [selectedDb, setSelectedDb] = useState<string | null>(paramName || null)
  const [dbDetail, setDbDetail] = useState<DatabaseDetail | null>(null)
  const [loadingDbs, setLoadingDbs] = useState(true)
  const [loadingDetail, setLoadingDetail] = useState(false)

  const [sql, setSql] = useState('SELECT * FROM ')
  const [result, setResult] = useState<QueryResponse | null>(null)
  const [executing, setExecuting] = useState(false)
  const [queryError, setQueryError] = useState<string | null>(null)
  const [exporting, setExporting] = useState(false)

  useEffect(() => {
    const fetchDatabases = async () => {
      try {
        const dbs = await listDatabases()
        setDatabases(dbs)
        if (paramName && dbs.some((db) => db.name === paramName)) {
          setSelectedDb(paramName)
        }
      } catch (err) {
        message.error('加载数据库列表失败')
      } finally {
        setLoadingDbs(false)
      }
    }
    fetchDatabases()
  }, [paramName])

  useEffect(() => {
    if (!selectedDb) {
      setDbDetail(null)
      return
    }

    const fetchDetail = async () => {
      setLoadingDetail(true)
      try {
        const detail = await getDatabase(selectedDb)
        setDbDetail(detail)
      } catch (err) {
        message.error('加载数据库详情失败')
      } finally {
        setLoadingDetail(false)
      }
    }
    fetchDetail()
  }, [selectedDb])

  const handleExecute = async () => {
    if (!selectedDb || !sql.trim()) {
      message.warning('请选择数据库并输入 SQL')
      return
    }

    setExecuting(true)
    setQueryError(null)

    try {
      const response = await executeQuery(selectedDb, { sql: sql.trim() })
      setResult(response)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '查询失败'
      setQueryError(errorMessage)
      setResult(null)
    } finally {
      setExecuting(false)
    }
  }

  const handleSqlGenerated = (generatedSql: string) => {
    setSql(generatedSql)
  }

  const handleExport = async (format: ExportFormat) => {
    if (!selectedDb || !sql.trim()) {
      message.warning('请选择数据库并输入 SQL')
      return
    }

    setExporting(true)
    try {
      const blob = await exportQuery(selectedDb, {
        sql: sql.trim(),
        format,
      })
      const filename = getDefaultFilename(format)
      downloadBlob(blob, filename)
      message.success(`导出成功: ${filename}`)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '导出失败'
      message.error(errorMessage)
    } finally {
      setExporting(false)
    }
  }

  const tabItems = [
    {
      key: 'query',
      label: 'SQL 查询',
      children: (
        <div>
          {selectedDb && (
            <NaturalQuery
              databaseName={selectedDb}
              onSqlGenerated={handleSqlGenerated}
            />
          )}

          <Card
            title="SQL 编辑器"
            extra={
              <Button
                type="primary"
                icon={<PlayCircleOutlined />}
                onClick={handleExecute}
                loading={executing}
                disabled={!selectedDb}
              >
                执行
              </Button>
            }
          >
            <SqlEditor
              value={sql}
              onChange={setSql}
              onExecute={handleExecute}
            />
          </Card>

          <ResultTable
            result={result}
            loading={executing}
            error={queryError}
            onExport={handleExport}
            exporting={exporting}
          />
        </div>
      ),
    },
    {
      key: 'metadata',
      label: '数据库结构',
      children: (
        <MetadataViewer
          metadata={dbDetail?.metadata || null}
          loading={loadingDetail}
        />
      ),
    },
  ]

  return (
    <div className="p-4">
      <div className="flex items-center gap-4 mb-4">
        <Button
          icon={<ArrowLeftOutlined />}
          onClick={() => navigate('/databases')}
        >
          返回
        </Button>

        <Select
          placeholder="选择数据库"
          value={selectedDb}
          onChange={setSelectedDb}
          loading={loadingDbs}
          style={{ width: 300 }}
          options={databases.map((db) => ({
            value: db.name,
            label: db.name,
          }))}
        />

        {loadingDetail && <Spin size="small" />}
      </div>

      <Tabs items={tabItems} />
    </div>
  )
}
