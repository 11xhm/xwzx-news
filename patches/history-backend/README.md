# 浏览历史后端模块

按收藏模块分层实现四个接口：

- `POST /api/history/add`，请求体 `{"newsId": 42}`。
- `GET /api/history/list?page=1&pageSize=10`，页大小 1–100。
- `DELETE /api/history/delete/{history_id}`。
- `DELETE /api/history/clear`。

接口复用现有 Authorization 认证、数据库会话和统一响应。每次浏览新增一条记录，列表按浏览时间和记录 ID 倒序，查询、删除和清空只作用于当前用户。新闻不存在或记录不属于用户时返回 404。列表的 `id` 是新闻 ID，新增 `historyId` 用于删除；时间字段为 `publishTime` 和 `viewTime`。

## 应用到后端

由于本次会话对 `E:\toutiao_backend` 的写入被操作系统拒绝，文件暂放此目录，尚未安装到后端。

在具有后端目录写入权限的 PowerShell 中运行：

```powershell
& '.\patches\history-backend\Apply-History.ps1' -BackendPath 'E:\toutiao_backend'
```

脚本先检查四个目标文件不存在，备份 main.py，再复制模块并挂载路由。不覆盖已有历史模块。也可手动将 models、schemas、crud、routers 下的 history.py 复制到后端对应目录，然后在 main.py 中添加 `from routers import history` 和 `app.include_router(history.router)`。

数据库使用 rules/database.sql 已定义的 history 表，不执行建库、删表或数据迁移。应用后重启后端。设计文档提及 Redis，但当前后端没有缓存基础设施，本模块沿用收藏模块的直接数据库访问方式。

## 验证

```powershell
& 'E:\toutiao_backend\.venv\Scripts\python.exe' '.\patches\history-backend\test_history.py' 'E:\toutiao_backend'
```

测试复用后端依赖，在 SQLite 内存数据库执行真实 SQL 和 ASGI 请求；不连接或修改 MySQL。覆盖重复浏览、倒序分页、新闻 ID 与历史 ID 的区别、用户隔离、删除不存在记录、空列表、重复清空、无效参数、无效令牌和不存在新闻。MySQL 实际联调需在安装模块后完成。
