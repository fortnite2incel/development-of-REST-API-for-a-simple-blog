from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Comment, Post

User = get_user_model()


class AuthorSerializer(serializers.ModelSerializer):
    """Minimal, read-only representation of a post/comment author."""

    class Meta:
        model = User
        fields = ("id", "username")
        read_only_fields = fields


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = (
            "id",
            "post",
            "author",
            "body",
            "created_at",
            "updated_at",
            "is_approved",
        )
        read_only_fields = ("id", "post", "author", "created_at", "updated_at", "is_approved")


class PostListSerializer(serializers.ModelSerializer):
    """Lightweight serializer used for the list endpoint."""

    author = AuthorSerializer(read_only=True)
    comments_count = serializers.IntegerField(source="comments.count", read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "author",
            "title",
            "created_at",
            "updated_at",
            "is_published",
            "comments_count",
        )


class PostDetailSerializer(serializers.ModelSerializer):
    """Full serializer used for retrieve/create/update."""

    author = AuthorSerializer(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "author",
            "title",
            "body",
            "created_at",
            "updated_at",
            "is_published",
        )
        read_only_fields = ("id", "author", "created_at", "updated_at")
