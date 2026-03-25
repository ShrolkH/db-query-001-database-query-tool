import { useState } from 'react'
import { useNavigation } from '@refinedev/core'
import { Create } from '@refinedev/antd'
import { Form, Input, Button, message, Alert } from 'antd'
import { upsertDatabase } from '../../services/database'

interface FormValues {
  name: string
  url: string
}

export function DatabaseCreate() {
  const [form] = Form.useForm<FormValues>()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { list } = useNavigation()

  const handleSubmit = async (values: FormValues) => {
    setLoading(true)
    setError(null)

    try {
      await upsertDatabase(values.name, { url: values.url })
      message.success('数据库连接添加成功')
      list('dbs')
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '添加失败'
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Create
      title="添加数据库连接"
      footerButtons={
        <>
          <Button onClick={() => list('dbs')}>取消</Button>
          <Button
            type="primary"
            loading={loading}
            onClick={() => form.submit()}
          >
            添加
          </Button>
        </>
      }
    >
      {error && (
        <Alert
          type="error"
          message="连接失败"
          description={error}
          showIcon
          closable
          onClose={() => setError(null)}
          className="mb-4"
        />
      )}

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
      >
        <Form.Item
          label="连接名称"
          name="name"
          rules={[
            { required: true, message: '请输入连接名称' },
            {
              pattern: /^[a-zA-Z0-9_-]+$/,
              message: '只能包含字母、数字、下划线和连字符',
            },
            { max: 100, message: '名称不能超过 100 个字符' },
          ]}
        >
          <Input placeholder="my-postgres-db" />
        </Form.Item>

        <Form.Item
          label="PostgreSQL 连接地址"
          name="url"
          rules={[
            { required: true, message: '请输入连接地址' },
            {
              pattern: /^postgresql:\/\/.*/,
              message: '连接地址必须以 postgresql:// 开头',
            },
          ]}
          extra="格式: postgresql://user:password@host:port/database"
        >
          <Input placeholder="postgresql://postgres:password@localhost:5432/mydb" />
        </Form.Item>
      </Form>
    </Create>
  )
}
