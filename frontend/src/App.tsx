import { Refine } from '@refinedev/core'
import { RefineThemes, ThemedLayoutV2, useNotificationProvider } from '@refinedev/antd'
import { BrowserRouter, Routes, Route, Outlet } from 'react-router-dom'
import routerBindings, {
  NavigateToResource,
  UnsavedChangesNotifier,
} from '@refinedev/react-router-v6'
import { ConfigProvider, App as AntdApp } from 'antd'
import zhCN from 'antd/locale/zh_CN'

import { dataProvider } from './services/api'
import { DatabaseList } from './components/DatabaseList'
import { DatabaseCreate } from './pages/databases/create'
import { QueryPage } from './pages/query'

import '@refinedev/antd/dist/reset.css'

function App() {
  return (
    <BrowserRouter>
      <ConfigProvider theme={RefineThemes.Blue} locale={zhCN}>
        <AntdApp>
          <Refine
            dataProvider={dataProvider}
            routerProvider={routerBindings}
            notificationProvider={useNotificationProvider}
            resources={[
              {
                name: 'dbs',
                list: '/databases',
                create: '/databases/create',
                show: '/databases/:id',
                meta: {
                  label: '数据库',
                },
              },
              {
                name: 'query',
                list: '/query',
                meta: {
                  label: '查询',
                },
              },
            ]}
            options={{
              syncWithLocation: true,
              warnWhenUnsavedChanges: true,
            }}
          >
            <Routes>
              <Route
                element={
                  <ThemedLayoutV2>
                    <Outlet />
                  </ThemedLayoutV2>
                }
              >
                <Route index element={<NavigateToResource resource="dbs" />} />
                <Route path="/databases">
                  <Route index element={<DatabaseList />} />
                  <Route path="create" element={<DatabaseCreate />} />
                  <Route path=":id" element={<QueryPage />} />
                </Route>
                <Route path="/query" element={<QueryPage />} />
              </Route>
            </Routes>
            <UnsavedChangesNotifier />
          </Refine>
        </AntdApp>
      </ConfigProvider>
    </BrowserRouter>
  )
}

export default App
