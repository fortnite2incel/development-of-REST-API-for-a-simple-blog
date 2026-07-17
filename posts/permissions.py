from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Read access for everyone (subject to queryset filtering elsewhere);
    write/delete access only for the object's author.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author_id == request.user.id
