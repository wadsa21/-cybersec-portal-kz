"""Role-based permissions within an organization."""
from __future__ import annotations

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOrganizationMember(BasePermission):
    """User must belong to at least one organization to use tenant endpoints."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(user and user.is_authenticated and user.memberships.exists())


class RoleRequired(BasePermission):
    """Write access requires one of `write_roles`; reads allowed to any member.

    Set `write_roles` on the view (defaults to admin + security_manager).
    """

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        allowed = getattr(view, "write_roles", None) or ("org_admin", "security_manager")
        return user.memberships.filter(role__in=allowed).exists()

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        allowed = getattr(view, "write_roles", None) or ("org_admin", "security_manager")
        return user_has_role_in_org(request.user, obj.organization_id, allowed)


def user_has_role_in_org(user, organization_id, roles) -> bool:
    if user.is_superuser:
        return True
    return user.memberships.filter(
        organization_id=organization_id, role__in=roles
    ).exists()
