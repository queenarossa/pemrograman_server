from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from catalog.models import Assignment, Course, Enrollment, Lesson, Submission
from users.models import User
from users.security import create_access_token

JSON = "application/json"


class Modul8SecurityTest(TestCase):
    def setUp(self):
        def user(name, role):
            return User.objects.create_user(
                username=name, password="TestPass123!", role=role
            )

        self.admin = user("admin_m8", "ADMIN")
        self.a = user("dosen_a", "LECTURER")
        self.b = user("dosen_b", "LECTURER")
        self.s1 = user("student_a", "STUDENT")
        self.s2 = user("student_b", "STUDENT")

        self.course = Course.objects.create(
            code="M8", title="Modul 8", lecturer=self.a
        )
        self.course_b = Course.objects.create(
            code="M8B", title="Modul 8 B", lecturer=self.b
        )
        self.course_new = Course.objects.create(
            code="M8N", title="Course Baru", lecturer=self.a
        )

        Enrollment.objects.create(student=self.s1, course=self.course)
        self.lesson = Lesson.objects.create(
            course=self.course, title="Lesson", content="Materi", order=1
        )
        self.task = Assignment.objects.create(
            course=self.course, title="Tugas", deadline=timezone.now()
        )
        self.sub = Submission.objects.create(
            assignment=self.task, student=self.s1, content="Jawaban"
        )

    def auth(self, user):
        return {"HTTP_AUTHORIZATION": "Bearer " + create_access_token(user)}

    # ===== 4 test contoh dari modul =====
    def test_enroll_other(self):
        r = self.client.post(
            "/api/enrollments",
            data={"student_id": self.s2.pk, "course_id": self.course.pk},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)

    def test_lesson_nonmember(self):
        r = self.client.get(f"/api/lessons/{self.lesson.pk}", **self.auth(self.s2))
        self.assertEqual(r.status_code, 403)

    def test_assignment_other_lecturer(self):
        r = self.client.patch(
            f"/api/assignments/{self.task.pk}",
            data={"title": "Baru"},
            content_type=JSON,
            **self.auth(self.b),
        )
        self.assertEqual(r.status_code, 403)

    def test_student_cannot_grade(self):
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"grade": 90},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)
        self.sub.refresh_from_db()
        self.assertIsNone(self.sub.grade)

    # ===== LAB A: Enrollment =====
    def test_A01_student_enroll_self(self):
        r = self.client.post(
            "/api/enrollments",
            data={"student_id": self.s1.pk, "course_id": self.course_new.pk},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 201)

    def test_A03_enroll_twice_conflict(self):
        r = self.client.post(
            "/api/enrollments",
            data={"student_id": self.s1.pk, "course_id": self.course.pk},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 409)

    def test_A04_student_list_only_own(self):
        Enrollment.objects.create(student=self.s2, course=self.course_b)
        r = self.client.get("/api/enrollments", **self.auth(self.s1))
        self.assertEqual(r.status_code, 200)
        ids = {row["student_id"] for row in r.json()}
        self.assertEqual(ids, {self.s1.pk})

    def test_A05_lecturer_cannot_see_other_course_enrollment(self):
        enr = Enrollment.objects.create(student=self.s2, course=self.course_b)
        r = self.client.get(f"/api/enrollments/{enr.pk}", **self.auth(self.a))
        self.assertEqual(r.status_code, 403)

    def test_A06_student_cannot_delete_enrollment(self):
        enr = Enrollment.objects.get(student=self.s1, course=self.course)
        r = self.client.delete(f"/api/enrollments/{enr.pk}", **self.auth(self.s1))
        self.assertEqual(r.status_code, 403)

    def test_A07_admin_delete_enrollment(self):
        enr = Enrollment.objects.get(student=self.s1, course=self.course)
        r = self.client.delete(f"/api/enrollments/{enr.pk}", **self.auth(self.admin))
        self.assertEqual(r.status_code, 204)

    # ===== LAB B: Lesson =====
    def test_B01_member_read_lesson(self):
        r = self.client.get(f"/api/lessons/{self.lesson.pk}", **self.auth(self.s1))
        self.assertEqual(r.status_code, 200)

    def test_B01b_member_read_course_lessons(self):
        r = self.client.get(f"/api/courses/{self.course.pk}/lessons", **self.auth(self.s1))
        self.assertEqual(r.status_code, 200)

    def test_B02b_nonmember_course_lessons(self):
        r = self.client.get(f"/api/courses/{self.course.pk}/lessons", **self.auth(self.s2))
        self.assertEqual(r.status_code, 403)

    def test_B03_student_cannot_create_lesson(self):
        r = self.client.post(
            "/api/lessons",
            data={"course_id": self.course.pk, "title": "X", "order": 5},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)

    def test_B04_owner_create_lesson(self):
        r = self.client.post(
            "/api/lessons",
            data={"course_id": self.course.pk, "title": "Baru", "order": 2},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 201)

    def test_B05_other_lecturer_patch_lesson(self):
        r = self.client.patch(
            f"/api/lessons/{self.lesson.pk}",
            data={"title": "Dibajak"},
            content_type=JSON,
            **self.auth(self.b),
        )
        self.assertEqual(r.status_code, 403)

    def test_B06_owner_move_lesson_to_other_lecturer_course(self):
        r = self.client.patch(
            f"/api/lessons/{self.lesson.pk}",
            data={"course_id": self.course_b.pk},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 403)

    def test_B07_admin_delete_lesson(self):
        r = self.client.delete(f"/api/lessons/{self.lesson.pk}", **self.auth(self.admin))
        self.assertEqual(r.status_code, 204)

    def test_lesson_duplicate_order_rejected(self):
        r = self.client.post(
            "/api/lessons",
            data={"course_id": self.course.pk, "title": "Kembar", "order": 1},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 400)

    # ===== LAB C: Assignment =====
    def test_C01_member_read_assignment(self):
        r = self.client.get(f"/api/assignments/{self.task.pk}", **self.auth(self.s1))
        self.assertEqual(r.status_code, 200)

    def test_C02_nonmember_read_assignment(self):
        r = self.client.get(f"/api/assignments/{self.task.pk}", **self.auth(self.s2))
        self.assertEqual(r.status_code, 403)

    def test_C03_student_cannot_create_assignment(self):
        r = self.client.post(
            "/api/assignments",
            data={
                "course_id": self.course.pk,
                "title": "Curang",
                "deadline": "2030-01-01T00:00:00",
            },
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)

    def test_C04_owner_create_assignment(self):
        r = self.client.post(
            "/api/assignments",
            data={
                "course_id": self.course.pk,
                "title": "Tugas Baru",
                "deadline": (timezone.now() + timedelta(days=7)).isoformat(),
            },
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 201)

    def test_C06_move_assignment_with_submission_conflict(self):
        other = Course.objects.create(
            code="M8C", title="Course Lain Dosen A", lecturer=self.a
        )
        r = self.client.patch(
            f"/api/assignments/{self.task.pk}",
            data={"course_id": other.pk},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 409)

    # ===== LAB D: Submission =====
    def test_D01_student_submit_own_without_grade(self):
        self.sub.delete()
        r = self.client.post(
            "/api/submissions",
            data={
                "assignment_id": self.task.pk,
                "student_id": self.s1.pk,
                "content": "Jawaban saya",
            },
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 201)
        self.assertIsNone(r.json()["grade"])

    def test_D02_student_submit_with_grade_zero(self):
        self.sub.delete()
        r = self.client.post(
            "/api/submissions",
            data={
                "assignment_id": self.task.pk,
                "student_id": self.s1.pk,
                "content": "x",
                "grade": 0,
            },
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)

    def test_D03_student_submit_for_other(self):
        r = self.client.post(
            "/api/submissions",
            data={
                "assignment_id": self.task.pk,
                "student_id": self.s2.pk,
                "content": "x",
            },
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)

    def test_D04_nonmember_student_submit(self):
        r = self.client.post(
            "/api/submissions",
            data={
                "assignment_id": self.task.pk,
                "student_id": self.s2.pk,
                "content": "x",
            },
            content_type=JSON,
            **self.auth(self.s2),
        )
        self.assertEqual(r.status_code, 403)

    def test_D05_student_read_other_submission(self):
        r = self.client.get(f"/api/submissions/{self.sub.pk}", **self.auth(self.s2))
        self.assertEqual(r.status_code, 403)

    def test_D06_student_patch_content_before_graded(self):
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"content": "Jawaban revisi"},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 200)
        self.sub.refresh_from_db()
        self.assertEqual(self.sub.content, "Jawaban revisi")

    def test_D07_lecturer_patch_grade(self):
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"grade": 90},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 200)
        self.sub.refresh_from_db()
        self.assertEqual(float(self.sub.grade), 90.0)

    def test_D08_lecturer_cannot_patch_content(self):
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"content": "diubah dosen"},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 403)

    def test_D09_other_lecturer_cannot_grade(self):
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"grade": 90},
            content_type=JSON,
            **self.auth(self.b),
        )
        self.assertEqual(r.status_code, 403)

    def test_D10_student_cannot_revise_after_graded(self):
        self.sub.grade = 80
        self.sub.save()
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"content": "revisi telat"},
            content_type=JSON,
            **self.auth(self.s1),
        )
        self.assertEqual(r.status_code, 403)

    def test_D11_student_cannot_delete_submission(self):
        r = self.client.delete(f"/api/submissions/{self.sub.pk}", **self.auth(self.s1))
        self.assertEqual(r.status_code, 403)

    def test_D12_admin_delete_submission(self):
        r = self.client.delete(f"/api/submissions/{self.sub.pk}", **self.auth(self.admin))
        self.assertEqual(r.status_code, 204)

    def test_D13_grade_over_100(self):
        r = self.client.patch(
            f"/api/submissions/{self.sub.pk}",
            data={"grade": 101},
            content_type=JSON,
            **self.auth(self.a),
        )
        self.assertEqual(r.status_code, 400)

    def test_D14_submission_without_token(self):
        r = self.client.get(f"/api/submissions/{self.sub.pk}")
        self.assertEqual(r.status_code, 401)
