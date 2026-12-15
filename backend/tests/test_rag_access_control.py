"""Tests for RAG access control and Qdrant retrieval."""

import unittest
from unittest.mock import MagicMock

from app.rag.access_control import (
    AccessScope,
    build_access_filter,
)
from app.vectorstore.vector_repository import VectorRepository


class AccessScopeTests(unittest.TestCase):

    def test_admin_has_unrestricted_access(self):
        scope = AccessScope(1, "ADMIN", None)

        self.assertIsNone(build_access_filter(scope))

    def test_employee_is_limited_to_department(self):
        scope = AccessScope(2, "EMPLOYEE", 10)

        query_filter = build_access_filter(scope)

        self.assertEqual(
            query_filter.must[0].key,
            "department_id",
        )

        self.assertEqual(
            query_filter.must[0].match.value,
            10,
        )

    def test_employee_without_department_is_denied(self):
        scope = AccessScope(2, "EMPLOYEE", None)

        with self.assertRaises(PermissionError):
            build_access_filter(scope)

    def test_invalid_role_is_rejected(self):
        with self.assertRaises(PermissionError):
            AccessScope(3, "MANAGER", 10)

    def test_invalid_user_id_is_rejected(self):
        with self.assertRaises(ValueError):
            AccessScope(0, "EMPLOYEE", 10)


class VectorRepositoryAccessTests(unittest.TestCase):

    def setUp(self):
        self.client = MagicMock()
        self.client.collection_exists.return_value = True

        # Mock the current Qdrant query_points response.
        self.client.query_points.return_value.points = []

        self.repository = VectorRepository(
            client=self.client,
            collection_name="test_documents",
        )

    def test_employee_search_passes_department_filter(self):
        scope = AccessScope(2, "EMPLOYEE", 10)

        self.repository.search(
            query_vector=[0.1, 0.2, 0.3],
            access_scope=scope,
            limit=5,
        )

        kwargs = self.client.query_points.call_args.kwargs

        self.assertEqual(
            kwargs["query_filter"].must[0].match.value,
            10,
        )

        self.assertEqual(kwargs["limit"], 5)

    def test_admin_search_has_no_department_filter(self):
        scope = AccessScope(1, "ADMIN", None)

        self.repository.search(
            query_vector=[0.1, 0.2, 0.3],
            access_scope=scope,
        )

        kwargs = self.client.query_points.call_args.kwargs

        self.assertIsNone(kwargs["query_filter"])

    def test_employee_without_department_never_reaches_qdrant(self):
        scope = AccessScope(2, "EMPLOYEE", None)

        with self.assertRaises(PermissionError):
            self.repository.search(
                query_vector=[0.1, 0.2, 0.3],
                access_scope=scope,
            )

        self.client.query_points.assert_not_called()

    def test_empty_query_vector_is_rejected(self):
        scope = AccessScope(1, "ADMIN", None)

        with self.assertRaises(ValueError):
            self.repository.search(
                query_vector=[],
                access_scope=scope,
            )

        self.client.query_points.assert_not_called()


if __name__ == "__main__":
    unittest.main()