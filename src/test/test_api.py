from types import SimpleNamespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from postgrest.exceptions import APIError

from src.app.main import app


class ApiTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        data_dir = patch("src.db.json_store.DATA_DIR", Path(directory.name))
        self.addCleanup(data_dir.stop)
        data_dir.start()
        context = TestClient(app)
        self.http = context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        self.database = Mock()
        self.database.auth.get_user.return_value = SimpleNamespace(
            user=SimpleNamespace(id="5c69eff6-60d0-4b82-89da-2465cad8eff8")
        )
        self.auth = {"Authorization": "Bearer test-token"}
        environment = patch.dict(
            "os.environ", SUPABASE_URL="https://test.invalid", SUPABASE_PUBLISHABLE_KEY="test-key",
        )
        factory = patch("src.api.auth_api.create_client", return_value=self.database)
        public = patch("src.api.db_api.get_client", return_value=self.database)
        self.addCleanup(environment.stop)
        self.addCleanup(factory.stop)
        self.addCleanup(public.stop)
        environment.start()
        factory.start()
        public.start()

    def test_health_and_public_lists(self):
        self.assertEqual(self.http.get("/health").status_code, 200)
        for path in ("/board/getall", "/item/getall"):
            self.assertEqual(self.http.get(path).json(), [])
        self.database.auth.get_user.assert_not_called()
        self.database.table.assert_not_called()

    def test_invalid_session_is_rejected(self):
        self.database.auth.get_user.return_value = None
        self.assertEqual(self.http.get("/aichat/history", headers=self.auth).status_code, 401)
        self.database.table.assert_not_called()

    def test_frontend_pages_and_assets(self):
        for path in ("/", "/ui/chat", "/ui/board", "/ui/items"):
            with self.subTest(path=path):
                response = self.http.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn("text/html", response.headers["content-type"])
                self.assertIn("/ui/assets/app.js", response.text)
        for path in ("/ui/assets/style.css", "/ui/assets/app.js"):
            self.assertEqual(self.http.get(path).status_code, 200)

    def test_catalog_list_filters_active_products(self):
        query = self.database.table.return_value.select.return_value
        category = query.eq.return_value
        sort = category.eq.return_value.order
        page = sort.return_value.order.return_value.range
        page.return_value.execute.return_value = SimpleNamespace(data=[])

        reply = self.http.get("/item/catalog?category=outerwear&sort=price_asc&offset=4&limit=2")
        self.assertEqual(reply.json(), [])
        query.eq.assert_called_once_with("is_active", True)
        category.eq.assert_called_once_with("category", "outerwear")
        sort.assert_called_once_with("price", desc=False)
        page.assert_called_once_with(4, 5)
        self.assertEqual(self.http.get("/item/catalog?limit=0").status_code, 422)

    def test_catalog_detail_only_reports_purchase_availability(self):
        product_id = "6da7cc52-62e0-4876-9b4a-3ddae6ffb3be"
        query = self.database.table.return_value.select.return_value
        result = query.eq.return_value.eq.return_value.limit.return_value.execute
        result.return_value = SimpleNamespace(data=[{
            "id": product_id, "name": "Coat", "description": "", "category": "outerwear",
            "price": 89000, "image_url": None, "created_at": None,
            "variants": [
                {"id": "3160ebe4-c1e4-4264-9bd7-2d4162f3262e", "color": "black", "size": "M", "stock": 0},
                {"id": "a53a743e-cf3d-4f90-9f5b-20dce844d560", "color": "black", "size": "L", "stock": 3},
            ],
        }])

        reply = self.http.get(f"/item/catalog/{product_id}")
        self.assertEqual(reply.status_code, 200)
        options = reply.json()["variants"]
        self.assertEqual([option["in_stock"] for option in options], [False, True])
        self.assertNotIn("stock", options[0])
        query.eq.return_value.eq.assert_called_once_with("is_active", True)
        result.return_value = SimpleNamespace(data=[])
        self.assertEqual(self.http.get(f"/item/catalog/{product_id}").status_code, 404)

    def test_catalog_management_requires_allowed_admin(self):
        products = "/item/catalog/admin/products"
        data = {"name": "Coat", "category": "outerwear", "price": 89000}
        user_id = self.database.auth.get_user.return_value.user.id
        self.assertEqual(self.http.post(products, json=data).status_code, 401)
        with patch.dict("os.environ", SHOP_ADMIN_USER_IDS="different-user"):
            self.assertEqual(self.http.post(products, json=data, headers=self.auth).status_code, 403)
        self.database.table.assert_not_called()

        table = self.database.table.return_value
        product_id = "6da7cc52-62e0-4876-9b4a-3ddae6ffb3be"
        table.insert.return_value.execute.return_value = SimpleNamespace(data=[{
            **data, "id": product_id, "created_at": None, "is_active": False,
        }])
        with patch.dict("os.environ", SHOP_ADMIN_USER_IDS=user_id):
            reply = self.http.post(products, json=data, headers=self.auth)
        self.assertEqual(reply.status_code, 201)
        self.assertFalse(reply.json()["is_active"])

    def test_catalog_variant_write_is_scoped_and_validated(self):
        product_id = "6da7cc52-62e0-4876-9b4a-3ddae6ffb3be"
        variant_id = "3160ebe4-c1e4-4264-9bd7-2d4162f3262e"
        path = f"/item/catalog/admin/products/{product_id}/variants/{variant_id}"
        user_id = self.database.auth.get_user.return_value.user.id
        table = self.database.table.return_value
        query = table.update.return_value
        record = {"sku": "COAT-M", "color": "black", "size": "M", "stock": 7}
        query.eq.return_value.eq.return_value.execute.return_value = SimpleNamespace(
            data=[{**record, "id": variant_id}],
        )
        with patch.dict("os.environ", SHOP_ADMIN_USER_IDS=user_id):
            invalid = self.http.put(path, json={**record, "stock": -1}, headers=self.auth)
            self.assertEqual(invalid.status_code, 422)
            table.update.assert_not_called()
            reply = self.http.put(path, json=record, headers=self.auth)
        self.assertEqual(reply.status_code, 200)
        query.eq.assert_called_once_with("product_id", product_id)
        query.eq.return_value.eq.assert_called_once_with("id", variant_id)

    @patch("src.app.aichat_app.ask_llm", return_value={"answer": "Hello", "model": "test-model"})
    def test_guest_chat_history_stays_with_its_browser(self, ask_llm):
        table = self.database.table.return_value
        filter_query = table.select.return_value
        history = filter_query.eq.return_value.order.return_value.order.return_value.limit.return_value
        history.execute.return_value = SimpleNamespace(data=[])
        table.insert.return_value.execute.return_value = SimpleNamespace(data=[{"id": "chat"}])

        reply = self.http.get("/aichat/history")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.headers["cache-control"], "no-store")
        self.assertIn("HttpOnly", reply.headers["set-cookie"])
        guest_id = filter_query.eq.call_args.args[1]
        self.assertTrue(guest_id.startswith("guest:"))
        self.assertNotIn(reply.cookies["aichat_guest"], guest_id)

        reply = self.http.post("/aichat/", json={"question": "Hello", "user_id": "ignored"})
        self.assertEqual(reply.json(), "Hello")
        record = table.insert.call_args.args[0]
        self.assertEqual(record["user_id"], guest_id)
        self.assertNotIn("owner_id", record)

        with TestClient(app) as other_browser:
            self.assertEqual(other_browser.get("/aichat/history").status_code, 200)
        self.assertNotEqual(filter_query.eq.call_args.args[1], guest_id)
        self.database.auth.get_user.assert_not_called()

    def test_chat_history_is_private_and_chronological(self):
        user_id = self.database.auth.get_user.return_value.user.id
        query = self.database.table.return_value.select.return_value
        history = query.eq.return_value.order.return_value.order.return_value.limit.return_value
        history.execute.return_value = SimpleNamespace(data=[
            {"question": "최근 질문", "answer": "최근 답변"},
            {"question": "이전 질문", "answer": "이전 답변"},
        ])
        reply = self.http.get("/aichat/history", headers=self.auth)
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.json()[0]["question"], "이전 질문")
        query.eq.assert_called_once_with("user_id", f"account:{user_id}")

    def test_crud_persists_in_files_and_only_changes_the_target(self):
        for resource, body, update in (
            ("board", {"title": "제목", "content": "내용"}, {"title": "수정"}),
            ("item", {"name": "상품", "price": 2500, "rate": 1.5}, {"price": 3000}),
        ):
            with self.subTest(resource=resource):
                first = self.http.post(f"/{resource}/create", json=body)
                second = self.http.post(f"/{resource}/create", json=body)
                self.assertEqual(first.status_code, 200)
                self.assertEqual(second.status_code, 200)
                target = first.json()["id"]
                other = second.json()
                with TestClient(app) as other_client:
                    self.assertEqual(other_client.get(f"/{resource}/get/{target}").json(), first.json())
                reply = self.http.put(f"/{resource}/modify/{target}", json={**body, **update})
                self.assertEqual(reply.status_code, 200)
                self.assertEqual(reply.json(), {"id": target, **body, **update})
                self.assertEqual(self.http.get(f"/{resource}/get/{other['id']}").json(), other)
                reply = self.http.delete(f"/{resource}/delete/{target}")
                self.assertEqual(reply.status_code, 200)
                self.assertEqual(self.http.get(f"/{resource}/getall").json(), [other])
                self.assertEqual(self.http.delete(f"/{resource}/delete/{target}").status_code, 404)
        self.database.table.assert_not_called()

    def test_database_error_is_reported_as_unavailable(self):
        query = self.database.table.return_value.select.return_value.eq.return_value.order.return_value.order.return_value.limit.return_value
        query.execute.side_effect = APIError({"message": "DB offline", "code": "08006"})
        reply = self.http.get("/aichat/history", headers=self.auth)
        self.assertEqual(reply.status_code, 503)

    @patch("src.app.aichat_app.ask_llm", return_value={"answer": "안녕하세요", "model": "test-model"})
    def test_chat_uses_verified_identity(self, ask_llm):
        user_id = self.database.auth.get_user.return_value.user.id
        table = self.database.table.return_value
        query = table.select.return_value
        history = query.eq.return_value.order.return_value.order.return_value.limit.return_value
        history.execute.return_value = SimpleNamespace(data=[])
        table.insert.return_value.execute.return_value = SimpleNamespace(data=[{"id": "chat"}])

        reply = self.http.post("/aichat/", json={"user_id": "ignored", "question": "안녕"}, headers=self.auth)
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.json(), "안녕하세요")
        query.eq.assert_called_once_with("user_id", f"account:{user_id}")
        record = table.insert.call_args.args[0]
        self.assertNotIn("owner_id", record)
        self.assertEqual(record["user_id"], f"account:{user_id}")
        ask_llm.assert_called_once()

    @patch("src.app.aichat_app.ask_llm", side_effect=TimeoutError)
    def test_chat_validation_and_provider_failure(self, ask_llm):
        for question in ("  ", "x" * 4001):
            reply = self.http.post("/aichat/", json={"question": question}, headers=self.auth)
            self.assertEqual(reply.status_code, 422)
        ask_llm.assert_not_called()
        table = self.database.table.return_value
        history = table.select.return_value.eq.return_value.order.return_value.order.return_value.limit.return_value
        history.execute.return_value = SimpleNamespace(data=[])
        reply = self.http.post("/aichat/", json={"question": "안녕"}, headers=self.auth)
        self.assertEqual(reply.status_code, 502)
        table.insert.assert_not_called()
