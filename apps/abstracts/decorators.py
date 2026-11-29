from functools import wraps
from typing import Any, Callable, Type

from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND

from django.db.models import QuerySet


def validate_serializer_data(serializer_class: Type[Serializer]) -> Callable:
    """Checks request.data with the serialis=zer. Wrong data: 400, the view does not run."""

    def decorator(func: Callable) -> Callable:

        @wraps(func)
        def wrapper(self: Any, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
            serializer = serializer_class(
                instance=kwargs.get('object'),
                data=request.data,
                context={'request': request},
                partial=request.method == 'PATCH'
            )
            if not serializer.is_valid():
                return DRFResponse(data=serializer.errors, status=HTTP_400_BAD_REQUEST)
            kwargs['serializer'] = serializer
            return func(self, request, *args, **kwargs)

        return wrapper

    return decorator


def find_object_by_pk(
    get_queryset: Callable[[DRFRequest], QuerySet],
    entity_name: str,
    check_permissions: bool = False,
) -> Callable:
    """Finds the objects by pk in get_queryset(request). Not found: 404, the view does not run."""

    def decorator(func: Callable) -> Callable:


        @wraps(func)
        def wrapper(self: Any, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
            pk: str = kwargs.get('pk', '')
            obj = get_queryset(request).filter(pk=pk).first() if pk.isdecimal() else None
            if obj is None:
                return DRFResponse(
                    data={'detail': f'{entity_name} not found.'}, status=HTTP_404_NOT_FOUND
                )
            if check_permissions:
                self.check_object_permissions(request, obj)
            kwargs['object'] = obj
            return func(self, request, *args, **kwargs)

        return wrapper

    return decorator


