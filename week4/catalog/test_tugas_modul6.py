from django.test import TestCase

from catalog.models import Course, Enrollment, Lesson
from users.models import User
from users.security import create_access_token


class LessonEnrollmentAPITest(TestCase):
    def setUp(self):
        self.lecturer = User.objects.create_user(
            username="t6_lecturer", password="test12345", role="LECTURER"
        )
        self.student = User.objects.create_user(
            username="t6_student", password="test12345", role="STUDENT"
        )
        self.admin = User.objects.create_user(
            username="t6_admin", password="test12345", role="ADMIN"
        )
        # Sejak Modul 8 semua endpoint ini butuh JWT; ADMIN boleh semuanya
        self.auth = {
            "HTTP_AUTHORIZATION": "Bearer " + create_access_token(self.admin)
        }
        self.course = Course.objects.create(
            code="T6", title="Tugas 6", lecturer=self.lecturer
        )
        self.lesson = Lesson.objects.create(
            course=self.course, title="Lesson 1", content="Isi", order=1
        )

    # ---------- 6 test wajib ----------
    def test_create_lesson_success(self):
        response = self.client.post(
            "/api/lessons",
            data={
                "course_id": self.course.id,
                "title": "Lesson Baru",
                "content": "Materi",
                "order": 2,
            },
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Lesson.objects.filter(course=self.course, order=2).exists()
        )

    def test_update_lesson_success(self):
        response = self.client.patch(
            f"/api/lessons/{self.lesson.id}",
            data={"title": "Judul Diubah"},
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 200)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, "Judul Diubah")

    def test_delete_lesson_success(self):
        response = self.client.delete(
            f"/api/lessons/{self.lesson.id}", **self.auth
        )
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Lesson.objects.filter(pk=self.lesson.id).exists())

    def test_create_lesson_course_not_found(self):
        response = self.client.post(
            "/api/lessons",
            data={"course_id": 99999999, "title": "X", "order": 1},
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 404)

    def test_enroll_student_success(self):
        response = self.client.post(
            "/api/enrollments",
            data={"student_id": self.student.id, "course_id": self.course.id},
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student, course=self.course
            ).exists()
        )

    def test_enroll_student_twice_fails(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        response = self.client.post(
            "/api/enrollments",
            data={"student_id": self.student.id, "course_id": self.course.id},
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 409)

    # ---------- test tambahan ----------
    def test_lesson_order_must_be_unique_in_course(self):
        response = self.client.post(
            "/api/lessons",
            data={"course_id": self.course.id, "title": "Kembar", "order": 1},
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 400)

    def test_only_student_can_be_enrolled(self):
        response = self.client.post(
            "/api/enrollments",
            data={"student_id": self.lecturer.id, "course_id": self.course.id},
            content_type="application/json",
            **self.auth,
        )
        self.assertEqual(response.status_code, 400)

    def test_list_lessons_limit(self):
        for n in range(2, 6):
            Lesson.objects.create(
                course=self.course, title=f"L{n}", content="x", order=n
            )
        response = self.client.get("/api/lessons?limit=3", **self.auth)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 3)

    def test_delete_enrollment(self):
        enr = Enrollment.objects.create(student=self.student, course=self.course)
        response = self.client.delete(
            f"/api/enrollments/{enr.id}", **self.auth
        )
        self.assertEqual(response.status_code, 204)
