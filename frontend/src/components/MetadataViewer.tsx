import { useState } from 'react'
import { Tree, Card, Table, Tag, Input, Empty } from 'antd'
import {
  TableOutlined,
  EyeOutlined,
  FolderOutlined,
} from '@ant-design/icons'
import type { DataNode } from 'antd/es/tree'
import type { DatabaseMetadata, TableInfo, ColumnInfo } from '../types/database'

interface MetadataViewerProps {
  metadata: DatabaseMetadata | null
  loading?: boolean
}

export function MetadataViewer({ metadata, loading }: MetadataViewerProps) {
  const [selectedTable, setSelectedTable] = useState<TableInfo | null>(null)
  const [searchText, setSearchText] = useState('')

  if (!metadata) {
    return (
      <Card title="数据库结构" loading={loading}>
        <Empty description="暂无元数据" />
      </Card>
    )
  }

  const filterTables = (tables: TableInfo[]) => {
    if (!searchText) return tables
    const lower = searchText.toLowerCase()
    return tables.filter(
      (t) =>
        t.name.toLowerCase().includes(lower) ||
        t.schema.toLowerCase().includes(lower)
    )
  }

  const buildTreeData = (): DataNode[] => {
    const schemaMap = new Map<string, TableInfo[]>()

    const filteredTables = filterTables(metadata.tables)
    const filteredViews = filterTables(metadata.views)

    for (const table of [...filteredTables, ...filteredViews]) {
      const existing = schemaMap.get(table.schema) || []
      existing.push(table)
      schemaMap.set(table.schema, existing)
    }

    return Array.from(schemaMap.entries()).map(([schema, tables]) => ({
      title: schema,
      key: schema,
      icon: <FolderOutlined />,
      children: tables.map((table) => ({
        title: (
          <span>
            {table.type === 'table' ? (
              <TableOutlined className="mr-1" />
            ) : (
              <EyeOutlined className="mr-1" />
            )}
            {table.name}
            <Tag
              color={table.type === 'table' ? 'blue' : 'green'}
              className="ml-2"
            >
              {table.type === 'table' ? '表' : '视图'}
            </Tag>
          </span>
        ),
        key: `${table.schema}.${table.name}`,
        isLeaf: true,
        data: table,
      })),
    }))
  }

  const handleSelect = (
    _: React.Key[],
    info: { node: DataNode & { data?: TableInfo } }
  ) => {
    if (info.node.data) {
      setSelectedTable(info.node.data)
    }
  }

  const columnTableColumns = [
    {
      title: '列名',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '数据类型',
      dataIndex: 'dataType',
      key: 'dataType',
    },
    {
      title: '可空',
      dataIndex: 'isNullable',
      key: 'isNullable',
      render: (value: boolean) => (
        <Tag color={value ? 'orange' : 'green'}>{value ? '是' : '否'}</Tag>
      ),
    },
    {
      title: '默认值',
      dataIndex: 'defaultValue',
      key: 'defaultValue',
      render: (value: string | null) => value || '-',
    },
  ]

  return (
    <div className="flex gap-4 h-full">
      <Card
        title="数据库结构"
        className="w-1/3"
        loading={loading}
        extra={
          <span className="text-gray-500 text-sm">
            {metadata.tables.length} 表, {metadata.views.length} 视图
          </span>
        }
      >
        <Input.Search
          placeholder="搜索表/视图..."
          value={searchText}
          onChange={(e) => setSearchText(e.target.value)}
          className="mb-4"
          allowClear
        />
        <Tree
          showIcon
          treeData={buildTreeData()}
          onSelect={handleSelect}
          defaultExpandAll
        />
      </Card>

      <Card
        title={
          selectedTable
            ? `${selectedTable.schema}.${selectedTable.name}`
            : '列详情'
        }
        className="flex-1"
        extra={
          selectedTable && (
            <Tag color={selectedTable.type === 'table' ? 'blue' : 'green'}>
              {selectedTable.type === 'table' ? '表' : '视图'}
            </Tag>
          )
        }
      >
        {selectedTable ? (
          <Table
            dataSource={selectedTable.columns}
            columns={columnTableColumns}
            rowKey="name"
            pagination={false}
            size="small"
          />
        ) : (
          <Empty description="选择一个表或视图查看列信息" />
        )}
      </Card>
    </div>
  )
}
