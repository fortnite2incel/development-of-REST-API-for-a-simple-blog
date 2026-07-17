from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions

from .models import Comment, Post
from .permissions import IsAuthorOrReadOnly
from .serializers import CommentSerializer, PostDetailSerializer, PostListSerializer


class PostListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/v1/posts/  -> paginated list of posts
                            (guests only see published posts;
                             authenticated users additionally see their own drafts)
    POST /api/v1/posts/  -> create a post (authenticated users only, author = request.user)
    """

    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ["is_published"]
    search_fields = ["title", "body"]
    ordering_fields = ["created_at", "updated_at"]

    def get_serializer_class(self):
        return PostListSerializer if self.request.method == "GET" else PostDetailSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Post.objects.filter(Q(is_published=True) | Q(author=user))
        return Post.objects.filter(is_published=True)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET           /api/v1/posts/{id}/  -> retrieve a single post
    PUT/PATCH     /api/v1/posts/{id}/  -> update (author only)
    DELETE        /api/v1/posts/{id}/  -> delete (author only)
    """

    serializer_class = PostDetailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Post.objects.filter(Q(is_published=True) | Q(author=user))
        return Post.objects.filter(is_published=True)


class PostCommentListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/v1/posts/{id}/comments/  -> list comments for a post
    POST /api/v1/posts/{id}/comments/  -> add a comment (authenticated users only,
                                           author = request.user)
    """

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_post(self):
        return get_object_or_404(Post, pk=self.kwargs["post_id"])

    def get_queryset(self):
        return Comment.objects.filter(post_id=self.kwargs["post_id"])

    def perform_create(self, serializer):
        post = self.get_post()
        serializer.save(author=self.request.user, post=post)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    PUT/PATCH/DELETE  /api/v1/comments/{id}/  -> only the comment's author may modify/delete it
    """

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    queryset = Comment.objects.all()
