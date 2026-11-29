from typing import Any

from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.abstracts.decorators import validate_serializer_data
from apps.abstracts.mixins import DRFResponseMixin
from apps.auths.constants import ACCESS_TOKEN_HEADER, REFRESH_TOKEN_HEADER
from apps.auths.serializers import LoginSerializer, RegisterSerializer, UserSerializer


class UserViewSet(DRFResponseMixin, ViewSet):
    """Register, login and the profile of the current user."""

    @action(methods=('POST',), detail=False, url_path='register', permission_classes=(AllowAny,))
    @validate_serializer_data(serializer_class=RegisterSerializer)
    def register(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        serializer: RegisterSerializer = kwargs['serializer']
        serializer.save()
        return DRFResponse(data=serializer.data, status=HTTP_201_CREATED)

    @action(methods=('POST',), detail=False, url_path='login', permission_classes=(AllowAny,))
    @validate_serializer_data(serializer_class=LoginSerializer)
    def login(self, request: DRFResponse, *args: Any, **kwargs: Any) -> DRFResponse:
        user = kwargs['serializer'].validated_data['user']
        refresh_token = RefreshToken.for_user(user)
        return DRFResponse(
            data=UserSerializer(user).data,
            status=HTTP_200_OK,
            headers={
                ACCESS_TOKEN_HEADER: str(refresh_token.access_token),
                REFRESH_TOKEN_HEADER: str(refresh_token),
            },
        )

    @action(methods=('GET', 'PATCH'), detail=False, url_path='me')
    def me(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        if request.method == 'PATCH':
            serializer = UserSerializer(request.user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
        return self.get_drf_response(
            request=request, data=request.user, serializer_class=UserSerializer
        )

class TokenRefreshHeaderView(TokenRefreshView):
    """Like TokenRefreshView, but the new access token comes in a header."""

    permission_classes = (AllowAny,)

    def post(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        response = super().post(request, *args, **kwargs)
        response[ACCESS_TOKEN_HEADER] = response.data.pop('access')
        return response
