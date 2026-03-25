import { Table, Card, Empty, Tag, Button, Dropdown, Space } from 'antd'
import { DownloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import type { MenuProps } from 'antd'
import type { QueryResponse } from '../types/query'
import type { ExportFormat } from '../types/query'

interface ResultTableProps {
  result: QueryResponse | null
  loading?: boolean
  error?: string | null
  onExport?: (format: ExportFormat) => Promise<void>
  exporting?: boolean
}

export function ResultTable({
  result,
  loading,
  error,
  onExport,
  exporting,
}: ResultTableProps) {
  if (error) {
    return (
      <Card className="mt-4">
        <div className="text-red-500">
          <strong>查询错误:</strong> {error}
        </div>
      </Card>
    )
  }

  if (!result && !loading) {
    return (
      <Card className="mt-4">
        <Empty description="执行查询以查看结果" />
      </Card>
    )
  }

  const columns: ColumnsType<Record<string, unknown>> = (result?.columns || []).map(
    (col) => ({
      title: col,
      dataIndex: col,
      key: col,
      ellipsis: true,
      render: (value: unknown) => {
        if (value === null || value === undefined) {
          return <span className="text-gray-400 italic">NULL</span>
        }
        if (typeof value === 'boolean') {
          return <Tag color={value ? 'green' : 'red'}>{value ? 'true' : 'false'}</Tag>
        }
        if (typeof value === 'object') {
          return <code>{JSON.stringify(value)}</code>
        }
        return String(value)
      },
    })
  )

  const exportMenuItems: MenuProps['items'] = [
    {
      key: 'csv',
      label: '导出为 CSV',
      onClick: () => onExport?.('csv'),
    },
    {
      key: 'json',
      label: '导出为 JSON',
      onClick: () => onExport?.('json'),
    },
  ]

  return (
    <Card
      className="mt-4"
      title="查询结果"
      extra={
        result && (
          <Space>
            <span className="text-gray-500">
              {result.rowCount} 行 · {result.executionTime.toFixed(2)} ms
            </span>
            {onExport && (
              <Dropdown menu={{ items: exportMenuItems }} placement="bottomRight">
                <Button icon={<DownloadOutlined />} loading={exporting}>
                  导出
                </Button>
              </Dropdown>
            )}
          </Space>
        )
      }
    >
      <Table
        dataSource={result?.rows || []}
        columns={columns}
        loading={loading}
        rowKey={(_, index) => String(index)}
        pagination={{
          pageSize: 50,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 行`,
        }}
        scroll={{ x: 'max-content', y: 400 }}
        size="small"
      />
    </Card>
  )
}
