from typing import Any

from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_204_NO_CONTENT
from rest_framework.viewsets import ViewSet

from django.db.models import Count, Q, QuerySet

from apps.abstracts.decorators import find_object_by_pk, validate_serializer_data
from apps.abstracts.mixins import DRFResponseMixin
from apps.blog.constants import (
    CACHE_TIMEOUT,
    CATEGORIES_CACHE_KEY,
    CATEGORY_QUERY_PARAM,
    STATUS_PUBLISHED,
    TAGS_CACHE_KEY,
)
from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.paginators import PostPagination
from apps.blog.permissions import IsAuthorOrStaff
from apps.blog.serializers import (
    CategorySerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from apps.blog.tasks import send_new_comment_email
from apps.blog.utils import make_unique_slug


def posts_with_details() -> QuerySet[Post]:
    """Posts with author, category, tags and the number of comments: no N+1."""
    return (
        Post.objects.select_related('author', 'category')
        .prefetch_related('tags')
        .annotate(comments_count=Count('comment'))
    )


def visible_posts(request: DRFRequest) -> QuerySet[Post]:
    """Published posts for everyone, plus the drafts of the current user."""
    posts = posts_with_details()
    if request.user.is_authenticated:
        return posts.filter(Q(status=STATUS_PUBLISHED) | Q(author=request.user))
    return posts.filter(status=STATUS_PUBLISHED)

def published_posts(request: DRFRequest) -> QuerySet[Post]:
    """Only published posts have comments. A draft does not exist for comment."""
    return Post.objects.filter(status=STATUS_PUBLISHED)


class CategoryViewSet(DRFResponseMixin, ViewSet):
    permission_classes = (AllowAny,)

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        return self.get_cached_list_response(
            cache_key=CATEGORIES_CACHE_KEY,
            queryset=Category.objects.order_by('name'),
            serializer_class=CategorySerializer,
            timeout=CACHE_TIMEOUT,
        )


class TagViewSet(DRFResponseMixin, ViewSet):
    permission_classes = (AllowAny,)

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        return self.get_cached_list_response(
            cache_key=TAGS_CACHE_KEY,
            queryset=Tag.objects.order_by('name'),
            serializer_class=TagSerializer,
            timeout=CACHE_TIMEOUT,
        )


class PostViewSet(DRFResponseMixin, ViewSet):
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrStaff)

    def get_post_response(
        self, request: DRFRequest, post: Post, status_code: int = HTTP_200_OK
    ) -> DRFResponse:
        """The post in the 'one post' format. We read it again to get comments_count."""
        return self.get_drf_response(
            request=request,
            data=posts_with_details().get(pk=post.pk),
            serializer_class=PostDetailSerializer,
            status_code=status_code,
        )

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        posts = posts_with_details().filter(status=STATUS_PUBLISHED).order_by('-created_at', '-id')
        category_slug = request.query_params.get(CATEGORY_QUERY_PARAM)
        if category_slug:
            posts = posts.filter(category__slug=category_slug)
        return self.get_drf_response(
            request=request,
            data=posts,
            serializer_class=PostListSerializer,
            many=True,
            paginator=PostPagination(),
        )

    @validate_serializer_data(serializer_class=PostWriteSerializer)
    def create(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        serializer: PostWriteSerializer = kwargs['serializer']
        post = serializer.save(
            author=request.user, slug=make_unique_slug(serializer.validated_data['title'])
        )
        return self.get_post_response(request, post, HTTP_201_CREATED)

    @find_object_by_pk(get_queryset=visible_posts, entity_name='Post')
    def retrieve(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        return self.get_drf_response(
            request=request, data=kwargs['object'], serializer_class=PostDetailSerializer
        )

    @find_object_by_pk(get_queryset=visible_posts, entity_name='Post', check_permissions=True)
    @validate_serializer_data(serializer_class=PostWriteSerializer)
    def partial_update(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        post = kwargs['serializer'].save()
        return self.get_post_response(request, post)

    @find_object_by_pk(get_queryset=visible_posts, entity_name='Post', check_permissions=True)
    def destroy(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        kwargs['object'].delete()
        return DRFResponse(status=HTTP_204_NO_CONTENT)

    @action(methods=('GET', 'POST'), detail=True, url_path='comments')
    @find_object_by_pk(get_queryset=published_posts, entity_name='Post')
    def comments(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        post = kwargs['object']
        if request.method == 'POST':
            serializer = CommentSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            comment = serializer.save(author=request.user, post=post)
            if post.author_id != request.user.id:
                send_new_comment_email.delay(comment.id)
            return DRFResponse(data=serializer.data, status=HTTP_201_CREATED)

        comments = Comment.objects.filter(post=post).select_related('author')
        return self.get_drf_response(
            request=request,
            data=comments.order_by('created_at', 'id'),
            serializer_class=CommentSerializer,
            many=True,
        )
