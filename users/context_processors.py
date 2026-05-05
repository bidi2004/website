from users.decorators import resolve_user_role


def current_user_role(request):
    role = None
    if getattr(request, "user", None) and request.user.is_authenticated:
        role = resolve_user_role(request.user)
    return {"current_user_role": role}
