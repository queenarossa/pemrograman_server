from django.test import TestCase

from catalog.models import Course
from users.models import User
from users.security import create_access_token


class Modul7SecurityTest(TestCase):
    def setUp(self):
        def make(name, role):
            return User.objects.create_user(
                username=name, password="TestPass123!", role=role
            )

        self.admin = make("m7_admin", "ADMIN")
        self.a = make("m7_dosen_a", "LECTURER")
        self.b = make("m7_dosen_b", "LECTURER")
        self.student = make("m7_student", "STUDENT")
        self.course = Course.objects.create(
            code="M7A", title="Course A", lecturer=self.a
        )

    def auth(self, user):
        return {"HTTP_AUTHORIZATION": "Bearer " + create_access_token(user)}

    # ---- Authentication ----
    def test_login_success(self):
        r = self.client.post(
            "/api/auth/login",
            data={"username": "m7_dosen_a", "password": "TestPass123!"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn("access_token", r.json())

    def test_login_wrong_password(self):
        r = self.client.post(
            "/api/auth/login",
            data={"username": "m7_dosen_a", "password": "salah"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 401)

    def test_me_with_token(self):
        r = self.client.get("/api/auth/me", **self.auth(self.a))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["role"], "LECTURER")

    def test_me_without_token(self):
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_me_invalid_token(self):
        r = self.client.get("/api/auth/me", HTTP_AUTHORIZATION="Bearer abc.def.ghi")
        self.assertEqual(r.status_code, 401)

    # ---- 4 skenario wajib Modul 7 ----
    def test_update_course_without_token(self):
        r = self.client.patch(
            f"/api/courses/{self.course.id}",
            data={"title": "X"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 401)

    def test_student_cannot_create_course(self):
        r = self.client.post(
            "/api/courses",
            data={"code": "S1", "title": "S", "lecturer_id": self.a.id},
            content_type="application/json",
            **self.auth(self.student),
        )
        self.assertEqual(r.status_code, 403)

    def test_other_lecturer_cannot_update_course(self):
        r = self.client.patch(
            f"/api/courses/{self.course.id}",
            data={"title": "Dibajak"},
            content_type="application/json",
            **self.auth(self.b),
        )
        self.assertEqual(r.status_code, 403)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Course A")

    def test_lecturer_cannot_transfer_ownership(self):
        r = self.client.patch(
            f"/api/courses/{self.course.id}",
            data={"lecturer_id": self.b.id},
            content_type="application/json",
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 403)
        self.course.refresh_from_db()
        self.assertEqual(self.course.lecturer_id, self.a.id)

    # ---- skenario tambahan ----
    def test_lecturer_create_for_self(self):
        r = self.client.post(
            "/api/courses",
            data={"code": "M7N", "title": "Baru", "lecturer_id": self.a.id},
            content_type="application/json",
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 201)

    def test_lecturer_create_for_other(self):
        r = self.client.post(
            "/api/courses",
            data={"code": "M7X", "title": "Baru", "lecturer_id": self.b.id},
            content_type="application/json",
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 403)

    def test_admin_can_update_any_course(self):
        r = self.client.patch(
            f"/api/courses/{self.course.id}",
            data={"title": "Oleh Admin"},
            content_type="application/json",
            **self.auth(self.admin),
        )
        self.assertEqual(r.status_code, 200)

    def test_student_cannot_delete_course(self):
        r = self.client.delete(
            f"/api/courses/{self.course.id}", **self.auth(self.student)
        )
        self.assertEqual(r.status_code, 403)

    def test_other_lecturer_cannot_delete_course(self):
        r = self.client.delete(
            f"/api/courses/{self.course.id}", **self.auth(self.b)
        )
        self.assertEqual(r.status_code, 403)

    def test_course_not_found_with_token(self):
        r = self.client.put(
            "/api/courses/99999999",
            data={
                "code": "Z", "title": "Z", "lecturer_id": self.a.id,
                "description": "", "is_active": True,
            },
            content_type="application/json",
            **self.auth(self.admin),
        )
        self.assertEqual(r.status_code, 404)
