from typing import Any, Type

from rest_framework.pagination import BasePagination
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_200_OK

from django.core.cache import cache
from django.db.models import QuerySet


class DRFResponseMixin:
    """Builds the API response from data and a serializer."""

    def get_drf_response(
            self,
            request: DRFRequest,
            data: Any,
            serializer_class: Type[Serializer],
            many: bool = False,
            paginator: BasePagination | None = None,
            status_code: int = HTTP_200_OK,
    ) -> DRFResponse:
        context = {'request': request}
        if paginator is not None and many:
            page = paginator.paginate_queryset(data, request, view=self)
            serializer = serializer_class(page, many=True, context=context)
            return paginator.get_paginated_response(serializer.data)

        serializer = serializer_class(data, many=many, context=context)
        return DRFResponse(data=serializer.data, status=status_code)


    def get_cached_list_response(
            self,
            cache_key: str,
            queryset: QuerySet,
            serializer_class: Type[Serializer],
            timeout: int,
    ) -> DRFResponse:
        """The list from the cache. Not there: read the database and save it."""
        data = cache.get(cache_key)
        if data is None:
            data = serializer_class(queryset, many=True).data
            cache.set(cache_key, data, timeout)
        return DRFResponse(data=data, status=HTTP_200_OK)
