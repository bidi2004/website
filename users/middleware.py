from users.user_mapping import get_or_create_custom_user


class EnsureCustomUserMappingMiddleware:
    """
    For compatibility with legacy auth users, ensure every authenticated request
    has a corresponding users.User row.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(request, "user", None) and request.user.is_authenticated:
            try:
                business_user = get_or_create_custom_user(request.user)
                request.user.role = business_user.role
                request.user.business_user = business_user
            except Exception:
                # Keep request available even if mapping fails unexpectedly.
                pass
        return self.get_response(request)
