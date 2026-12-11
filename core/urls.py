
from core.views import handler
from django.urls import path

urlpatterns = [
    path('health/', handler),
]