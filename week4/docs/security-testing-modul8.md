# Laporan Pengujian Keamanan — Modul 8

Isi kolom **Aktual** dan **PASS/FAIL** setelah menguji di Swagger. Sembunyikan token dan password di screenshot.

Akun uji (dari `seed_modul8`): `admin_lms` (ADMIN), `dosen_a` / `dosen_b` (LECTURER), `mhs_1` (STUDENT, terdaftar di M8A), `mhs_2` (STUDENT, tidak terdaftar).

## LAB A — Enrollment
| ID | Endpoint / role | Harapan | Aktual | PASS/FAIL |
|---|---|---|---|---|
| A01 | POST /enrollments / mhs_1 untuk dirinya, Course M8N | 201 | | |
| A02 | POST /enrollments / mhs_1 atas nama mhs_2 | 403 | | |
| A03 | Ulangi A01 | 409 | | |
| A04 | GET /enrollments / mhs_1 | 200 (hanya miliknya) | | |
| A05 | GET /enrollments/{id milik Course B} / dosen_a | 403 | | |
| A06 | DELETE /enrollments/{id} / mhs_1 | 403 | | |
| A07 | DELETE /enrollments/{id percobaan} / admin_lms | 204 | | |

## LAB B — Lesson
| ID | Endpoint / role | Harapan | Aktual | PASS/FAIL |
|---|---|---|---|---|
| B01 | GET /lessons/{id} / mhs_1 (peserta) | 200 | | |
| B02 | GET /lessons/{id} / mhs_2 (bukan peserta) | 403 | | |
| B03 | POST /lessons / mhs_1 | 403 | | |
| B04 | POST /lessons / dosen_a (Course M8A) | 201 | | |
| B05 | PATCH /lessons/{id} / dosen_b | 403 | | |
| B06 | PATCH /lessons/{id} `{"course_id": Course B}` / dosen_a | 403 | | |
| B07 | DELETE /lessons/{id percobaan} / admin_lms | 204 | | |

## LAB C — Assignment
| ID | Endpoint / role | Harapan | Aktual | PASS/FAIL |
|---|---|---|---|---|
| C01 | GET /assignments/{id} / mhs_1 | 200 | | |
| C02 | GET /assignments/{id} / mhs_2 | 403 | | |
| C03 | POST /assignments / mhs_1 | 403 | | |
| C04 | POST /assignments / dosen_a | 201 | | |
| C05 | PATCH /assignments/{id} / dosen_b | 403 | | |
| C06 | PATCH `{"course_id": Course lain dosen_a}` pada Assignment yang punya Submission / dosen_a | 409 | | |
| C07 | DELETE /assignments/{id tanpa Submission} / admin_lms | 204 | | |

## LAB D — Submission
| ID | Endpoint / role | Harapan | Aktual | PASS/FAIL |
|---|---|---|---|---|
| D01 | POST /submissions / mhs_1, tanpa grade | 201 | | |
| D02 | POST /submissions / mhs_1 dengan `"grade": 0` | 403 | | |
| D03 | POST /submissions / mhs_1 dengan `student_id` mhs_2 | 403 | | |
| D04 | POST /submissions / mhs_2 (bukan peserta) | 403 | | |
| D05 | GET /submissions/{id milik mhs_1} / mhs_2 | 403 | | |
| D06 | PATCH `{"content": "revisi"}` / mhs_1 sebelum dinilai | 200 | | |
| D07 | PATCH `{"grade": 90}` / dosen_a | 200 | | |
| D08 | PATCH `{"content": "x"}` / dosen_a | 403 | | |
| D09 | PATCH `{"grade": 90}` / dosen_b | 403 | | |
| D10 | PATCH `{"content": "x"}` / mhs_1 setelah dinilai | 403 | | |
| D11 | DELETE /submissions/{id} / mhs_1 | 403 | | |
| D12 | DELETE /submissions/{id percobaan} / admin_lms | 204 | | |
| D13 | PATCH `{"grade": 101}` / dosen_a | 400 | | |
| D14 | GET /submissions/{id} tanpa token | 401 | | |

## Checklist
- [ ] JWT aktif pada Enrollment, Lesson, Assignment, Submission, dan `/courses/{id}/lessons`
- [ ] Filter daftar (STUDENT/LECTURER) dilakukan sebelum `limit`
- [ ] Course asal dan tujuan diperiksa saat memindahkan Lesson/Assignment
- [ ] Grade hanya oleh dosen pengampu atau ADMIN
- [ ] Mahasiswa tidak bisa merevisi setelah dinilai
- [ ] `python manage.py check` dan `python manage.py test` lulus

## Batasan praktikum
Deadline belum ditegakkan; Submission belum unik per mahasiswa dan Assignment; belum ada pengujian konkurensi; keamanan Django Admin terpisah dari API.
