from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login, logout
from rest_framework.exceptions import ValidationError

from accounts.serializers import RegistrationSerializer, SignInSerializer
from accounts.services import RegistrationService
from rest_framework.decorators import api_view
from accounts.exceptions import UserAlreadyExistsError

@api_view(["POST"])
def sign_up(request):
    serializer = RegistrationSerializer(data=request.data)
    if not serializer.is_valid():
        if not request.data:
            return JsonResponse(status=400, data={"message": "Тело запроса обязательно"})
        if len(serializer.errors) > 1:
            return JsonResponse(status=400, data={"message": "Некорректный логин и пароль для регистрации"})
        error_message = str(next(iter(serializer.errors.values()))[0])
        return JsonResponse(status=400, data={"message": error_message})
    service = RegistrationService()
    try:
        user = service.create_new_user(serializer.validated_data["username"], serializer.validated_data["password"],)
    except UserAlreadyExistsError:
        return JsonResponse(status=409, data = {"message": "username занят"} )
    login(request, user)
    return JsonResponse(status=201, data = {"username": user.username})


@api_view(["POST"])
def sign_in(request):
    serializer = SignInSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    username, password = serializer.validated_data["username"], serializer.validated_data["password"]
    auth_result = authenticate(request, username=username, password=password)
    if not auth_result:
        return JsonResponse(status=401, data={"message": "неверные данные"})
    login(request, user=auth_result)
    return JsonResponse(status=200, data={"username": request.user.username})


@api_view(["POST"])
def sign_out(request):
    if not request.user.is_authenticated:
        return JsonResponse(status=401, data={"message": "пользователь не авторизован"})
    logout(request)
    return HttpResponse(status=204)


@api_view(["GET"])
def current_user(request):
    if not request.user.is_authenticated:
        return JsonResponse(status=401, data={"message": "пользователь не авторизован"})
    return JsonResponse(status=200, data={"username": request.user.username})













