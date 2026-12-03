# 新闻资讯 App · 前端

基于 **Vue 3 + Vite + Vant 4 + Pinia** 的移动端新闻资讯应用，配套
[toutiao_backend](https://github.com/11xhm/toutiao_backend) 使用。

支持分类浏览、新闻详情、收藏、浏览历史、中英双语、深色模式，以及 AI 流式问答。

---

## 技术栈

| 层 | 选型 |
|---|---|
| 框架 | Vue 3.5（`<script setup>` 组合式 API）|
| 构建 | Vite 7 |
| UI 组件库 | Vant 4（移动端）|
| 状态管理 | Pinia 3（含持久化插件）|
| 路由 | Vue Router 4 |
| 国际化 | vue-i18n 9（中/英）|
| HTTP | Axios |
| 富文本渲染 | marked + DOMPurify（AI 回复的 Markdown，防 XSS）|

---

## 功能

### ✅ 已实现

- **新闻浏览**：8 个分类横向切换、下拉刷新、上拉加载更多、骨架屏
- **新闻详情**：正文排版、相关推荐、悬浮收藏按钮
- **用户体系**：注册、登录、个人资料、修改密码
- **收藏 / 浏览历史**：列表、单条删除、清空
- **AI 问答**：SSE 流式输出、Markdown 渲染、气泡对话界面
- **外观**：4 套主题（浅色/深色/蓝/绿）、中英双语切换
- **移动端适配**：安全区适配、按压反馈、图片懒加载

### 🚧 规划中

- AI 问答展示引用来源（对应后端 Agent 的 RAG 能力）
- 新闻搜索页
- 离线缓存（PWA）

---

## 页面

| 路由 | 页面 | 说明 |
|---|---|---|
| `/home` | 首页 | 分类标签 + 新闻流，首条为大图卡片 |
| `/news/detail/:id` | 新闻详情 | 正文 + 相关推荐 |
| `/category` | 分类 | 分类磁贴网格 |
| `/favorite` | 我的收藏 | 需登录 |
| `/history` | 浏览历史 | 需登录 |
| `/aichat` | AI 问答 | SSE 流式对话 |
| `/my` | 我的 | 用户中心入口 |
| `/profile` | 个人信息 | 头像、简介、改密码 |
| `/settings` | 设置 | 主题、语言 |
| `/login` / `/register` | 登录 / 注册 | |

---

## 目录结构

```
src/
├── config/
│   └── api.js            # 后端地址（支持 VITE_API_BASE_URL 覆盖）
├── router/index.js       # 路由表
├── store/
│   ├── user.js           # 用户与令牌
│   ├── theme.js          # 主题（品牌色 + 深浅模式）
│   ├── language.js       # 语言
│   └── modules/
│       ├── news.js       # 分类、列表、详情
│       ├── favorite.js   # 收藏
│       └── history.js    # 浏览历史
├── views/                # 11 个页面
├── components/
│   ├── NewsItem.vue      # 新闻卡片（普通 / 首条大图两种形态）
│   └── TabBar.vue        # 底部标签栏
├── i18n/                 # 中英文案
├── utils/format.js       # 相对时间、阅读数、分类名
├── style.css             # 设计令牌 + Vant 主题映射 + 组件皮肤
└── main.js
```

---

## 快速开始

### 1. 环境要求

- Node.js **20.19+ 或 22.12+**（Vite 7 要求，Ubuntu 自带的 18.x 会报错）

### 2. 安装

```bash
npm install
```

### 3. 配置后端地址

默认连接 `http://127.0.0.1:8000`。如需修改，在项目根目录新建 `.env`：

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 4. 启动

```bash
npm run dev      # 开发，默认 http://localhost:5173
npm run build    # 生产构建到 dist/
```

> 后端需先启动，否则分类和新闻列表拉不到数据。

---

## 设计系统

### 令牌驱动，而非散落硬编码

`style.css` 先定义一套语义化令牌，再把 **30 个 Vant 变量**映射上去：

```css
:root {
  --brand-color: #e93b3d;         /* 品牌色 */
  --text-primary: #1a1a1a;        /* 文字灰阶 */
  --bg-page: #f4f5f7;
  --bg-card: #ffffff;

  /* 关键：把 Vant 变量接到自己的令牌上 */
  --van-primary-color: var(--brand-color);
  --van-tabbar-item-active-color: var(--brand-color);
  /* ...共 30 个 */
}
```

**这样改一个 `--brand-color`，全站 Vant 组件跟着变。**
若只改 `--primary-color` 而不映射，Vant 组件会永远保持默认蓝——这是很多项目的通病。

### 深浅模式

```
JS 设置 <html data-theme="dark">
  → CSS 中 html[data-theme='dark'] 覆盖整套令牌
  → 所有页面（含 Vant 组件）自动切换
```

### 主题切换

`store/theme.js` 只负责两件事：写 `--brand-color`、写 `data-theme`。
4 套主题共用同一套令牌，新增主题只需加一条配置。

---

## AV 问答（SSE）

前端不直接请求大模型，而是请求自己的后端 `/api/ai/chat`：

```
浏览器 ──POST /api/ai/chat──▶ 后端 ──▶ 大模型
        ◀── data: {...} ────
```

- API Key 只存在于后端环境变量，前端不接触任何密钥
- 后端转发的是 OpenAI 格式的 `choices[0].delta.content`，前端增量拼接
- Markdown 经 `marked` 解析后用 `DOMPurify` 清洗，防止 XSS

> 若后端未配置 `AI_API_KEY`，该接口返回 503，聊天框会提示"服务端未配置"，
> 不影响其他功能。

---

## 后续规划

- [ ] AI 回复展示引用来源卡片（点击跳转对应新闻）
- [ ] 新闻搜索页 + 搜索历史
- [ ] 图片加载失败兜底与占位图
- [ ] 单元测试（Vitest）与组件测试
- [ ] PWA 离线缓存

---

## License

MIT
