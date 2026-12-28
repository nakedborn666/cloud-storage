from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import (
    BasePasswordHasher,
    check_password,
    identify_hasher,
)
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APIClient, APITestCase

from accounts.exceptions import UserAlreadyExistsError
from accounts.service import RegistrationService

User = get_user_model()


class RegistrationServiceTest(TestCase):
    def test_new_user_added_and_password_is_hash(self):
        reg_service = RegistrationService()
        new_user = reg_service.create_new_user("голый", "5382941")
        self.assertIsInstance(identify_hasher(new_user.password), BasePasswordHasher)
        self.assertNotEqual(new_user.password, "5382941")
        self.assertTrue(check_password("5382941", new_user.password))
        self.assertFalse(check_password("вфлдвжф", new_user.password))

    def test_duplicate_user(self):
        reg_service = RegistrationService()
        reg_service.create_new_user("голый", "5382941")
        with self.assertRaises(UserAlreadyExistsError):
            reg_service.create_new_user("голый", "53829")

    def test_other_integrity_error_is_reraised(self):
        reg_service = RegistrationService()
        with (
            patch.object(
                User.objects,
                "create_user",
                side_effect=IntegrityError("NOT NULL constraint failed"),
            ),
            self.assertRaises(IntegrityError),
        ):
            reg_service.create_new_user("новый_юзер", "53829")


class SignUpInOutTest(APITestCase):
    def test_sign_up_api_201(self):
        api_client = APIClient()
        response = api_client.post(
            "/api/auth/sign-up",
            data={"username": "гоалаааа", "password": "21247821"},
            format="json",
        )
        user = User.objects.get(username=response.json()["username"])
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.headers["Content-Type"], "application/json")
        self.assertEqual(response.json()["username"], "гоалаааа")
        self.assertNotIn("password", response.json())
        self.assertNotEqual("21247821", user.password)
        self.assertTrue(user.check_password("21247821"))
        self.assertFalse(user.check_password("fhjoladks"))
        self.assertIn("sessionid", response.cookies)

    def test_sign_in_api_200(self):
        api_client = APIClient()
        user = User.objects.create_user(username="галый", password="123456")
        response = api_client.post(
            "/api/auth/sign-in",
            data={"username": "галый", "password": "123456"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("sessionid", response.cookies)
        self.assertEqual(response.json()["username"], user.username)

    def test_sign_in_api_401(self):
        api_client = APIClient()
        User.objects.create_user(username="галый", password="123456")
        response1 = api_client.post(
            "/api/auth/sign-in",
            data={"username": "галый", "password": "12345d"},
            format="json",
        )
        response2 = api_client.post(
            "/api/auth/sign-in",
            data={"username": "гвыфвфы", "password": "123456"},
            format="json",
        )
        self.assertEqual(response1.status_code, 401)
        self.assertEqual(response2.status_code, 401)
        self.assertEqual(response1.json(), response2.json())
        self.assertNotIn("username", response2.json())
        self.assertNotIn("sessionid", response1.cookies)

    def test_sign_out_api(self):
        api_client = APIClient()
        user = User.objects.create_user(username="галый", password="123456")
        response1 = api_client.post(
            "/api/auth/sign-in",
            data={"username": "галый", "password": "123456"},
            format="json",
        )
        response2 = api_client.post(
            "/api/auth/sign-out",
        )
        self.assertEqual(response2.status_code, 204)
        self.assertEqual(response2.content, b"")
        self.assertEqual(response2.cookies["sessionid"].value, "")

    def test_sign_out_api_without_sign_in(self):
        api_client = APIClient()
        User.objects.create_user(username="галый", password="123456")
        response = api_client.post(
            "/api/auth/sign-out",
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.headers["Content-Type"], "application/json")
        self.assertNotEqual(response.content, b"")
        self.assertIn("message", response.json())

    def test_sign_out_without_user(self):
        api_client = APIClient()
        response = api_client.post("/api/auth/sign-out")
        self.assertEqual(response.status_code, 401)

    def test_current_user_authenticated(self):
        api_client = APIClient()
        User.objects.create_user(username="галый", password="123456")
        api_client.post(
            "/api/auth/sign-in",
            data={"username": "галый", "password": "123456"},
            format="json",
        )
        response = api_client.get("/api/user/me")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"username": "галый"})
        api_client.post(
            "/api/auth/sign-out",
        )
        response2 = api_client.get("/api/user/me")
        self.assertEqual(response2.status_code, 401)
        self.assertEqual(response2.json(), {"message": "пользователь не авторизован"})

    def test_current_user_not_authenticated(self):
        api_client = APIClient()
        response = api_client.get("/api/user/me")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.headers["Content-Type"], "application/json")
        self.assertEqual(response.json(), {"message": "пользователь не авторизован"})

    def test_incorrect_registration_body(self):
        api_client = APIClient()
        response = api_client.post(
            "/api/auth/sign-up",
            data={"username": "", "password": "213"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"message": "Некорректный логин и пароль для регистрации"}
        )
        response2 = api_client.post(
            "/api/auth/sign-up",
            data={"username": "галый", "password": "213"},
            format="json",
        )
        self.assertEqual(response2.status_code, 400)
        self.assertEqual(
            response2.json(),
            {"message": "Слишком короткий пароль (минимум 6 символов)"},
        )
        self.assertNotIn("username", response.json())
        self.assertNotIn("username", response2.json())
        response3 = api_client.post("/api/auth/sign-up")
        self.assertEqual(response3.json(), {"message": "Тело запроса обязательно"})
