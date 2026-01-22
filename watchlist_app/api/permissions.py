from rest_framework.permissions import IsAdminUser, BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(IsAdminUser):
    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS or
            super().has_permission(request, view)
        )


class ReviewUserOrReadOnly(IsAdminUser):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        else:
            return obj.review_user == request.user or request.user.is_staff
