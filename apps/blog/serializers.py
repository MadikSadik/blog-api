from rest_framework.serializers import IntegerField, ModelSerializer

from apps.auths.serializers import UserShortSerializer
from apps.blog.models import Category, Comment, Post, Tag


class CategorySerializer(ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug')

class TagSerializer(ModelSerializer):
    class Meta:
        model = Tag
        fields = ('id', 'name', 'slug')

class PostListSerializer(ModelSerializer):
    author = UserShortSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = (
            'id', 'title', 'slug', 'author', 'category', 'tags', 'comments_count', 'created_at',
        )

class PostDetailSerializer(PostListSerializer):
    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + ('body', 'updated_at')


class PostWriteSerializer(ModelSerializer):
    class Meta:
        model = Post
        fields = ('title', 'body', 'category', 'tags', 'status')


class CommentSerializer(ModelSerializer):
    author = UserShortSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'author', 'body', 'created_at')
