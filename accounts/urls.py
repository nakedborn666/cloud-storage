from rest_framework.routers import SimpleRouter

from accounts.views import AuthViewSet, UserViewSet

router = SimpleRouter(trailing_slash="")
router.register("auth", AuthViewSet, basename="auth")
router.register("user", UserViewSet, basename="user")

urlpatterns = [
    *router.urls,
]
