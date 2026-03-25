import { useState } from 'react'
import { Input, Button, Card, Alert, Spin } from 'antd'
import { RobotOutlined, ThunderboltOutlined } from '@ant-design/icons'
import { generateSql } from '../services/query'

interface NaturalQueryProps {
  databaseName: string
  onSqlGenerated: (sql: string) => void
}

export function NaturalQuery({ databaseName, onSqlGenerated }: NaturalQueryProps) {
  const [prompt, setPrompt] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [generatedSql, setGeneratedSql] = useState<string | null>(null)

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      setError('请输入查询描述')
      return
    }

    setLoading(true)
    setError(null)
    setGeneratedSql(null)

    try {
      const response = await generateSql(databaseName, { prompt: prompt.trim() })
      setGeneratedSql(response.sql)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'SQL 生成失败'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const handleUseQuery = () => {
    if (generatedSql) {
      onSqlGenerated(generatedSql)
      setGeneratedSql(null)
      setPrompt('')
    }
  }

  return (
    <Card
      title={
        <span>
          <RobotOutlined className="mr-2" />
          自然语言查询
        </span>
      }
      className="mb-4"
    >
      <div className="flex gap-2 mb-4">
        <Input.TextArea
          placeholder="用自然语言描述你想查询的内容，例如：查询所有用户的邮箱和创建时间"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          autoSize={{ minRows: 2, maxRows: 4 }}
          disabled={loading}
        />
        <Button
          type="primary"
          icon={<ThunderboltOutlined />}
          onClick={handleGenerate}
          loading={loading}
        >
          生成 SQL
        </Button>
      </div>

      {error && (
        <Alert
          type="error"
          message={error}
          showIcon
          closable
          onClose={() => setError(null)}
          className="mb-4"
        />
      )}

      {loading && (
        <div className="text-center py-4">
          <Spin tip="正在生成 SQL..." />
        </div>
      )}

      {generatedSql && (
        <div className="bg-gray-50 p-4 rounded">
          <div className="flex justify-between items-center mb-2">
            <span className="text-gray-500 text-sm">生成的 SQL:</span>
            <Button type="primary" size="small" onClick={handleUseQuery}>
              使用此查询
            </Button>
          </div>
          <pre className="bg-white p-3 rounded border overflow-x-auto">
            <code>{generatedSql}</code>
          </pre>
        </div>
      )}
    </Card>
  )
}
