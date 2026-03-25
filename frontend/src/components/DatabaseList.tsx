import { useList, useDelete, useNavigation } from '@refinedev/core'
import { List, useTable } from '@refinedev/antd'
import { Table, Button, Space, Popconfirm, message } from 'antd'
import {
  PlusOutlined,
  DeleteOutlined,
  DatabaseOutlined,
  SearchOutlined,
} from '@ant-design/icons'
import type { DatabaseConnection } from '../types/database'

export function DatabaseList() {
  const { create, show } = useNavigation()
  const { mutate: deleteOne } = useDelete()

  const { tableProps } = useTable<DatabaseConnection>({
    resource: 'dbs',
    syncWithLocation: true,
  })

  const handleDelete = (name: string) => {
    deleteOne(
      {
        resource: 'dbs',
        id: name,
      },
      {
        onSuccess: () => {
          message.success('数据库连接已删除')
        },
        onError: () => {
          message.error('删除失败')
        },
      }
    )
  }

  const columns = [
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
      render: (name: string) => (
        <Space>
          <DatabaseOutlined />
          {name}
        </Space>
      ),
    },
    {
      title: '连接地址',
      dataIndex: 'url',
      key: 'url',
      ellipsis: true,
      render: (url: string) => {
        const maskedUrl = url.replace(/:([^@]+)@/, ':****@')
        return maskedUrl
      },
    },
    {
      title: '创建时间',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date: string) => new Date(date).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'actions',
      render: (_: unknown, record: DatabaseConnection) => (
        <Space>
          <Button
            type="primary"
            icon={<SearchOutlined />}
            onClick={() => show('dbs', record.name)}
          >
            查询
          </Button>
          <Popconfirm
            title="确定要删除这个数据库连接吗？"
            onConfirm={() => handleDelete(record.name)}
            okText="确定"
            cancelText="取消"
          >
            <Button danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <List
      title="数据库连接"
      headerButtons={
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => create('dbs')}
        >
          添加数据库
        </Button>
      }
    >
      <Table
        {...tableProps}
        rowKey="name"
        columns={columns}
        pagination={false}
      />
    </List>
  )
}
