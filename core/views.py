import django.http
from django.shortcuts import render
from django.http import JsonResponse

def handler(request):
    if request.method != "GET":
        return JsonResponse({"message": "Метод не поддерживается"}, status=405)

    return JsonResponse({"status": "ok"})


