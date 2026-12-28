from django.contrib.auth import authenticate, login, logout
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from accounts.exceptions import UserAlreadyExistsError
from accounts.serializers import RegistrationSerializer, SignInSerializer
from accounts.service import RegistrationService


class AuthViewSet(ViewSet):
    @action(methods=["post"], detail=False, url_path="sign-up")
    def sign_up(self, request):
        serializer = RegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            if not request.data:
                return Response(
                    status=400, data={"message": "Тело запроса обязательно"}
                )

            if len(serializer.errors) > 1:
                return Response(
                    status=400,
                    data={"message": "Некорректный логин и пароль для регистрации"},
                )

            error_message = str(next(iter(serializer.errors.values()))[0])
            return Response(status=400, data={"message": error_message})

        service = RegistrationService()

        try:
            user = service.create_new_user(
                serializer.validated_data["username"],
                serializer.validated_data["password"],
            )
        except UserAlreadyExistsError:
            return Response(status=409, data={"message": "username занят"})

        login(request, user)
        return Response(status=201, data={"username": user.username})

    @action(methods=["post"], detail=False, url_path="sign-in")
    def sign_in(self, request):
        serializer = SignInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username, password = (
            serializer.validated_data["username"],
            serializer.validated_data["password"],
        )
        auth_result = authenticate(request, username=username, password=password)
        if not auth_result:
            return Response(status=401, data={"message": "неверные данные"})
        login(request, user=auth_result)
        return Response(status=200, data={"username": request.user.username})

    @action(methods=["post"], detail=False, url_path="sign-out")
    def sign_out(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})
        logout(request)
        return Response(status=204)


class UserViewSet(ViewSet):
    @action(methods=["get"], detail=False, url_path="me")
    def current_user(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})
        return Response(status=200, data={"username": request.user.username})
