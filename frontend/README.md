# Database Query Tool - Frontend

React 前端应用，提供数据库管理、元数据浏览、SQL 查询和自然语言查询界面。

## 技术栈

- React 18
- TypeScript (strict mode)
- Refine 5
- Ant Design 5
- TailwindCSS
- Monaco Editor
- Vite

## 快速开始

### 1. 安装依赖

```bash
npm install
# 或
pnpm install
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 默认配置 VITE_API_BASE_URL=/api/v1 已可用
```

### 3. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

## 功能

### 数据库管理

- 添加多种数据库连接 (PostgreSQL, MySQL, Oracle, 达梦)
- 查看所有数据库连接列表
- 删除数据库连接

### 元数据浏览

- 查看数据库表和视图列表
- 按 schema 分组显示
- 查看表/视图的列详情

### SQL 查询

- Monaco Editor SQL 编辑器
- 执行 SQL SELECT 查询
- 查看查询结果表格
- 支持大数据集滚动

### 自然语言查询

- 输入自然语言问题
- AI 生成 SQL 查询
- 一键执行生成的 SQL

## 项目结构

```
frontend/
├── src/
│   ├── main.tsx             # 应用入口
│   ├── App.tsx              # 主应用组件
│   ├── components/          # React 组件
│   ├── pages/               # 页面组件
│   ├── services/            # API 客户端
│   ├── types/               # TypeScript 类型
│   └── utils/               # 工具函数
├── tests/                   # 测试
├── package.json             # 项目配置
├── tsconfig.json            # TypeScript 配置
├── tailwind.config.js       # TailwindCSS 配置
└── vite.config.ts           # Vite 配置
```

## 开发

### 构建生产版本

```bash
npm run build
```

### 运行测试

```bash
npm run test
```

### 类型检查

```bash
tsc --noEmit
```

### 代码格式化

```bash
npm run format
npm run lint
```
