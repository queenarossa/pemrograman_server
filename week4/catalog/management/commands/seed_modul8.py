from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Assignment, Course, Enrollment, Lesson
from users.models import User

PASSWORD = "Test12345!"


class Command(BaseCommand):
    help = "Membuat akun dan data uji untuk pengujian Swagger Modul 7 dan 8"

    def handle(self, *args, **options):
        def make_user(username, role, **extra):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": role, "email": f"{username}@example.com", **extra},
            )
            if created:
                user.set_password(PASSWORD)
            user.role = role
            user.save()
            return user

        # Akun ADMIN untuk Swagger dan Django Admin
        admin = make_user(
            "admin_lms", "ADMIN", is_staff=True, is_superuser=True
        )
        # Jika superuser lama bernama "admin", pastikan role-nya ADMIN
        User.objects.filter(username="admin").update(role="ADMIN")

        dosen_a = make_user("dosen_a", "LECTURER")
        dosen_b = make_user("dosen_b", "LECTURER")
        s1 = make_user("mhs_1", "STUDENT")
        s2 = make_user("mhs_2", "STUDENT")

        course_a, _ = Course.objects.get_or_create(
            code="M8A",
            defaults={"title": "Course A (dosen_a)", "lecturer": dosen_a},
        )
        Course.objects.get_or_create(
            code="M8B",
            defaults={"title": "Course B (dosen_b)", "lecturer": dosen_b},
        )
        course_baru, _ = Course.objects.get_or_create(
            code="M8N",
            defaults={"title": "Course Baru (untuk tes enroll)", "lecturer": dosen_a},
        )

        # mhs_1 sudah terdaftar di Course A, BELUM di Course Baru
        Enrollment.objects.get_or_create(student=s1, course=course_a)

        Lesson.objects.get_or_create(
            course=course_a,
            order=1,
            defaults={"title": "Lesson 1 Course A", "content": "Materi pertama"},
        )
        Assignment.objects.get_or_create(
            course=course_a,
            title="Tugas 1 Course A",
            defaults={
                "description": "Tugas uji",
                "deadline": timezone.now() + timedelta(days=7),
            },
        )

        self.stdout.write(self.style.SUCCESS("Data uji Modul 8 siap."))
        self.stdout.write(f"Password semua akun uji: {PASSWORD}")
        for u in (admin, dosen_a, dosen_b, s1, s2):
            self.stdout.write(f"  id={u.id:<3} {u.username:<10} {u.role}")
        for c in Course.objects.filter(code__in=["M8A", "M8B", "M8N"]):
            self.stdout.write(f"  course id={c.id:<3} {c.code}")
