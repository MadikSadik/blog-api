from rest_framework.routers import SimpleRouter

from django.urls import include, path

from apps.auths.views import TokenRefreshHeaderView, UserViewSet

router = SimpleRouter(trailing_slash=False)
router.register(prefix='users', viewset=UserViewSet, basename='user')

urlpatterns = [
    path('v1/token/refresh', TokenRefreshHeaderView.as_view()),
    path('v1/', include(router.urls)),
]
