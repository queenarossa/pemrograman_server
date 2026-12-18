# Laporan Penugasan Modul 8 — Pembatasan Hak Akses
Nama: ______   NIM: ______
(Simpan sebagai PDF: NIM_Nama_Modul8.pdf. Jangan tampilkan password/JWT pada screenshot.)

## A. Hasil Pengujian Swagger

Untuk setiap nomor: tempel screenshot (login → Authorize → Execute → response), lalu tulis penjelasannya.

### 1. Enrollment — mahasiswa mendaftarkan dirinya sendiri pada Course baru (harapan 201)
- Akun: mhs_1 | Endpoint: POST /api/enrollments | Body: `{"student_id": <id mhs_1>, "course_id": <id M8N>}`
- [screenshot]
- Penjelasan: Mahasiswa boleh mendaftarkan dirinya sendiri (student_id sama dengan id pada token), Course ada, dan belum terdaftar, sehingga API mengembalikan 201 Created.

### 2. Enrollment — mahasiswa mendaftarkan mahasiswa lain (harapan 403)
- Akun: mhs_1 | Body: `student_id` = id mhs_2
- [screenshot]
- Penjelasan: STUDENT hanya boleh mendaftarkan dirinya sendiri. student_id berbeda dengan id pengguna di token, jadi ditolak 403 Forbidden.

### 3. Enrollment — mendaftar ulang pada Course yang sama (harapan 409)
- Akun: mhs_1 | Ulangi request no. 1
- [screenshot]
- Penjelasan: Pasangan mahasiswa-Course sudah ada, sehingga terjadi konflik data dan API membalas 409 Conflict.

### 4. Lesson — membaca Lesson pada Course yang diikuti (harapan 200)
- Akun: mhs_1 | GET /api/lessons/{id} (Course M8A)
- [screenshot]
- Penjelasan: mhs_1 terdaftar pada M8A (membership lewat Enrollment), jadi boleh membaca materi: 200 OK.

### 5. Lesson — membaca Lesson pada Course yang tidak diikuti (harapan 403)
- Akun: mhs_2 | GET /api/lessons/{id} (Course M8A)
- [screenshot]
- Penjelasan: mhs_2 tidak terdaftar pada M8A, jadi akses ditolak 403.

### 6. Lesson — dosen menambah Lesson pada Course yang diampunya (harapan 201)
- Akun: dosen_a | POST /api/lessons | Body: `{"course_id": <id M8A>, "title": "Lesson 2", "content": "Materi", "order": 2}`
- [screenshot]
- Penjelasan: dosen_a adalah pemilik M8A dan nomor order belum dipakai, sehingga Lesson dibuat: 201 Created.

### 7. Assignment — dosen membuat Assignment pada Course yang diampunya (harapan 201)
- Akun: dosen_a | POST /api/assignments | Body: `{"course_id": <id M8A>, "title": "Tugas 2", "description": "Uji", "deadline": "2026-12-31T23:59:00"}`
- [screenshot]
- Penjelasan: Role LECTURER dan pemilik Course, maka Assignment berhasil dibuat: 201.

### 8. Assignment — mahasiswa membaca Assignment pada Course yang diikuti (harapan 200)
- Akun: mhs_1 | GET /api/assignments/{id}
- [screenshot]
- Penjelasan: Mahasiswa peserta Course boleh melihat tugas: 200 OK.

### 9. Assignment — mahasiswa mencoba membuat Assignment (harapan 403)
- Akun: mhs_1 | POST /api/assignments
- [screenshot]
- Penjelasan: Pembuatan Assignment hanya untuk ADMIN dan LECTURER, role STUDENT ditolak 403.

### 10. Submission — mahasiswa mengirim jawaban sendiri tanpa grade (harapan 201)
- Akun: mhs_1 | POST /api/submissions | Body: `{"assignment_id": <id>, "student_id": <id mhs_1>, "content": "Jawaban saya"}`
- [screenshot]
- Penjelasan: Mahasiswa terdaftar pada Course tugas, mengirim atas nama sendiri, dan tidak menyertakan grade, sehingga Submission dibuat dengan grade null: 201.

### 11. Submission — dosen pengampu memberi nilai (harapan 200)
- Akun: dosen_a | PATCH /api/submissions/{id} | Body: `{"grade": 90}`
- [screenshot]
- Penjelasan: Dosen pengampu Course boleh mengubah grade (hanya field grade): 200 OK.

### 12. Submission — mahasiswa mengubah jawaban yang sudah dinilai (harapan 403)
- Akun: mhs_1 | PATCH /api/submissions/{id} | Body: `{"content": "revisi"}`
- [screenshot]
- Penjelasan: Submission yang sudah punya grade terkunci bagi mahasiswa, sehingga revisi ditolak 403.

## B. Jawaban Pertanyaan Pemahaman (tulis ulang dengan bahasamu sendiri)

1. **Perbedaan Authentication dan Authorization**
   Authentication adalah proses memastikan siapa penggunanya (contohnya login dengan username dan password, lalu mendapat JWT). Authorization adalah proses menentukan apa yang boleh dilakukan pengguna yang sudah dikenali itu, berdasarkan role, kepemilikan Course, dan keikutsertaan di Course. Authentication dulu, baru authorization.

2. **Mengapa mahasiswa tidak boleh membaca Lesson pada Course yang tidak diikuti?**
   Materi Course hanya diperuntukkan bagi peserta yang terdaftar (Enrollment). Jika semua mahasiswa bisa membaca, isi Course bocor ke orang yang tidak berhak, dan status "terdaftar" tidak ada artinya. Aturan ini juga menjaga hak dosen atas materinya.

3. **Mengapa mahasiswa tidak boleh memberi nilai pada tugasnya sendiri?**
   Nilai adalah penilaian objektif oleh dosen pengampu (atau ADMIN). Jika mahasiswa bisa mengubah nilainya, ada konflik kepentingan dan nilai tidak bisa dipercaya. Karena itu pemeriksaan dilakukan di server, bukan di sisi pengguna.

4. **Perbedaan status 401 dan 403**
   401 Unauthorized: pengguna belum terautentikasi (token tidak ada, salah, atau kedaluwarsa). 403 Forbidden: pengguna sudah dikenali tetapi tidak punya izin untuk aksi itu (role, kepemilikan, atau keikutsertaan tidak sesuai).
