"""使用 SQLite 内存库运行真实 SQL 和 ASGI 请求，不修改 MySQL 数据。"""
import json
from pathlib import Path
import sys
import unittest
from datetime import datetime, timedelta

SOURCE = Path(__file__).resolve().parent
BACKEND = Path(sys.argv.pop(1)) if len(sys.argv) > 1 else Path('E:/toutiao_backend')
sys.path.insert(0, str(BACKEND))
for name in ('models', 'schemas', 'crud', 'routers'):
    package = __import__(name)
    package.__path__ = [str(SOURCE / name), *package.__path__]

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from config.db_config import get_db
from models.news import Category, News
from models.users import User, UserToken
from models.history import History
from routers.history import router
from utils.exception_handlers import register_exception_handlers


class AsyncSessionAdapter:
    """保留生产 CRUD 的 await 接口，在测试中执行内存 SQLite SQL。"""
    def __init__(self, session):
        self.session = session

    async def execute(self, stmt):
        return self.session.execute(stmt)

    def add(self, item):
        self.session.add(item)

    async def commit(self):
        self.session.commit()

    async def refresh(self, item):
        self.session.refresh(item)


class HistoryTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = create_engine('sqlite://')
        for table in (Category.__table__, News.__table__, User.__table__, UserToken.__table__, History.__table__):
            table.create(self.engine)
        self.session = Session(self.engine, expire_on_commit=False)
        self.session.add(Category(id=1, name='测试', sort_order=0))
        self.session.add(News(id=42, title='新闻', content='正文', category_id=1, views=0))
        for user_id in (1, 2):
            self.session.add(User(id=user_id, username=f'user{user_id}', password='test'))
            self.session.add(UserToken(user_id=user_id, token=f'test{user_id}', expires_at=datetime.now() + timedelta(days=1)))
        self.session.commit()
        self.app = FastAPI()
        register_exception_handlers(self.app)
        self.app.include_router(router)

        async def override_db():
            yield AsyncSessionAdapter(self.session)

        self.app.dependency_overrides[get_db] = override_db

    def tearDown(self):
        self.session.close()
        self.engine.dispose()

    async def request(self, method, path, body=None, token='test1'):
        path, _, query = path.partition('?')
        payload = json.dumps(body).encode() if body is not None else b''
        scope = {
            'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1',
            'method': method, 'scheme': 'http', 'path': path, 'raw_path': path.encode(),
            'query_string': query.encode(), 'root_path': '',
            'headers': [(b'authorization', token.encode()), (b'content-type', b'application/json')],
            'server': ('test', 80), 'client': ('test', 1),
        }
        messages = []

        async def receive():
            return {'type': 'http.request', 'body': payload, 'more_body': False}

        async def send(message):
            messages.append(message)

        await self.app(scope, receive, send)
        code = next(m['status'] for m in messages if m['type'] == 'http.response.start')
        data = json.loads(b''.join(m.get('body', b'') for m in messages if m['type'] == 'http.response.body'))
        return code, data

    async def add(self, token='test1'):
        code, response = await self.request('POST', '/api/history/add', {'newsId': 42}, token)
        self.assertEqual(code, 200)
        self.assertEqual(set(response['data']), {'id', 'userId', 'newsId', 'viewTime'})
        return response['data']['id']

    async def test_add_list_pagination_and_same_news_repeated(self):
        first = await self.add()
        second = await self.add()
        self.assertNotEqual(first, second)
        await self.add('test2')
        _, result = await self.request('GET', '/api/history/list?page=1&pageSize=1')
        self.assertEqual(result['data']['total'], 2)
        self.assertTrue(result['data']['hasMore'])
        item = result['data']['list'][0]
        self.assertEqual((item['id'], item['historyId']), (42, second))
        self.assertIn('publishTime', item)
        self.assertNotIn('publishedTime', item)
        _, result = await self.request('GET', '/api/history/list?page=2&pageSize=1')
        self.assertEqual(result['data']['list'][0]['historyId'], first)
        self.assertFalse(result['data']['hasMore'])
        _, result = await self.request('GET', '/api/history/list?page=3&pageSize=1')
        self.assertEqual(result['data']['list'], [])

    async def test_delete_by_history_id_and_user_scope(self):
        first = await self.add()
        second = await self.add()
        code, _ = await self.request('DELETE', f'/api/history/delete/{first}', token='test2')
        self.assertEqual(code, 404)
        code, _ = await self.request('DELETE', f'/api/history/delete/{first}')
        self.assertEqual(code, 200)
        code, _ = await self.request('DELETE', f'/api/history/delete/{first}')
        self.assertEqual(code, 404)
        _, result = await self.request('GET', '/api/history/list')
        self.assertEqual([x['historyId'] for x in result['data']['list']], [second])

    async def test_clear_only_current_user_and_empty_clear(self):
        await self.add()
        other = await self.add('test2')
        for _ in range(2):
            code, _ = await self.request('DELETE', '/api/history/clear')
            self.assertEqual(code, 200)
        _, result = await self.request('GET', '/api/history/list')
        self.assertEqual(result['data'], {'list': [], 'total': 0, 'hasMore': False})
        _, result = await self.request('GET', '/api/history/list', token='test2')
        self.assertEqual(result['data']['list'][0]['historyId'], other)

    async def test_validation_missing_news_and_authentication(self):
        for method, path, body in (
            ('POST', '/api/history/add', {'newsId': 0}),
            ('GET', '/api/history/list?page=0', None),
            ('GET', '/api/history/list?pageSize=101', None),
            ('DELETE', '/api/history/delete/-1', None),
        ):
            self.assertEqual((await self.request(method, path, body))[0], 422)
        self.assertEqual((await self.request('POST', '/api/history/add', {'newsId': 999}))[0], 404)
        for method, path, body in (
            ('POST', '/api/history/add', {'newsId': 42}),
            ('GET', '/api/history/list', None),
            ('DELETE', '/api/history/delete/1', None),
            ('DELETE', '/api/history/clear', None),
        ):
            self.assertEqual((await self.request(method, path, body, 'invalid'))[0], 401)


if __name__ == '__main__':
    unittest.main()
