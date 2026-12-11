from django.urls import path
from . import views


urlpatterns = [
    path('auth/sign-up', views.sign_up),
    path('auth/sign-in', views.sign_in),
    path('auth/sign-out', views.sign_out),
    path('user/me', views.current_user),
]

