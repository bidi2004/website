from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from users.models import User as BusinessUser


def get_business_user(auth_user):
    """Return the business-side user row matched by username."""
    if not getattr(auth_user, "is_authenticated", False):
        return None
    return BusinessUser.objects.filter(username=auth_user.username).first()


def resolve_user_role(user):
    """Resolve role from Django auth user, groups, or business user mapping."""
    if not getattr(user, "is_authenticated", False):
        return None
    if user.is_superuser:
        return "admin"
    role = getattr(user, "role", None)
    if role:
        return role
    group = user.groups.filter(name__in=["admin", "dispatcher", "driver", "customer"]).first()
    if group:
        return group.name
    business_user = get_business_user(user)
    return business_user.role if business_user else None


def group_required(*group_names):
    """Require one of the given business roles for a view."""
    def decorator(view_func):
        @login_required(login_url="login")
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            role = resolve_user_role(request.user)
            if role in group_names or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            return render(request, "dashboard/admin_permission_denied.html", status=403)
        return wrapper
    return decorator


role_required = group_required
