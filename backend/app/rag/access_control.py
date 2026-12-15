"""
RAG Access Control

Controls which document chunks an authenticated user
is permitted to retrieve from Qdrant.
"""

from dataclasses import dataclass

from qdrant_client import models


@dataclass(frozen=True)
class AccessScope:
    """Represents the authenticated user's access scope."""

    user_id: int
    role: str
    department_id: int | None

    def __post_init__(self):
        # Normalize role for consistent authorization checks.
        normalized_role = self.role.strip().upper()
        object.__setattr__(self, "role", normalized_role)

        if self.user_id <= 0:
            raise ValueError("User ID must be positive.")

        if normalized_role not in {"ADMIN", "EMPLOYEE"}:
            raise PermissionError("Unsupported user role.")

        if self.department_id is not None and self.department_id <= 0:
            raise ValueError("Department ID must be positive.")


def build_access_filter(
    access_scope: AccessScope,
) -> models.Filter | None:
    """
    Build a Qdrant filter based on the authenticated user's role.

    ADMIN:
        Can retrieve documents from all departments.

    EMPLOYEE:
        Can retrieve documents only from their department.

    EMPLOYEE without department:
        Access is denied.
    """

    if access_scope.role == "ADMIN":
        return None

    if access_scope.role == "EMPLOYEE":

        if access_scope.department_id is None:
            raise PermissionError(
                "Employee is not assigned to a department."
            )

        return models.Filter(
            must=[
                models.FieldCondition(
                    key="department_id",
                    match=models.MatchValue(
                        value=access_scope.department_id
                    ),
                )
            ]
        )

    raise PermissionError("Access denied.")