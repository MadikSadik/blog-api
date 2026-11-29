from typing import Any

from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request as DRFRequest

from apps.blog.models import Post


class IsAuthorOrStaff(BasePermission):
    """Reading: everyone. PATCH: the author. DELETE: the author or a staff user."""

    message = 'You can change only your own posts.'

    def has_object_permission(self, request: DRFRequest, view: Any, obj: Post) -> bool:
        if request.method in SAFE_METHODS:
            return True
        if obj.author_id == request.user.id:
            return True
        return request.method == 'DELETE' and request.user.is_staff
