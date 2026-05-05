from users.models import User as CustomUser


def get_or_create_custom_user(request_user):
    """
    Ensure the currently logged-in Django auth user has a mapped users.User record.
    This avoids cross-table type mismatch issues in business models that use users.User.
    """
    custom_user = CustomUser.objects.filter(username=request_user.username).first()
    if custom_user:
        changed = False
        if (custom_user.email or "") != (request_user.email or ""):
            custom_user.email = request_user.email or ""
            changed = True
        if (custom_user.first_name or "") != (request_user.first_name or ""):
            custom_user.first_name = request_user.first_name or ""
            changed = True
        if (custom_user.last_name or "") != (request_user.last_name or ""):
            custom_user.last_name = request_user.last_name or ""
            changed = True
        if custom_user.is_active != request_user.is_active:
            custom_user.is_active = request_user.is_active
            changed = True
        if changed:
            custom_user.save(
                update_fields=["email", "first_name", "last_name", "is_active"]
            )
        return custom_user

    role = "admin" if (request_user.is_superuser or request_user.is_staff) else "customer"
    return CustomUser.objects.create(
        username=request_user.username,
        email=request_user.email or "",
        first_name=request_user.first_name or "",
        last_name=request_user.last_name or "",
        role=role,
        is_active=request_user.is_active,
    )
