# Feature Specification: TeamDeck MVP

**Feature Branch**: `001-teamdeck-mvp`

**Created**: 2026-11-27

**Status**: Draft

**Input**: User description: "TeamDeck MVP, sesuai PRD.md bagian A (A1-A7) dan spesifikasi bersama
bagian C, tunduk pada .specify/memory/constitution.md v1.0.0. Tulis dalam bahasa Indonesia dan
rujuk ID F-01 sampai F-14. Temuan di DESIGN.md §11 diperlakukan sebagai hal yang perlu
diklarifikasi bila belum diputuskan."

## Clarifications

### Session 2026-11-27

- Q: Dengan cara apa MVP mengenali berkas rahasia agar tidak ikut commit? → A: Dari nama berkas,
  ditambah pola isi untuk private key dan format token yang umum.
- Q: Worker mana yang boleh menerima tugas yang dialihkan saat sebuah akun kena limit? → A: Worker
  tanpa tugas aktif yang rolenya boleh mengedit; wilayah tanggung jawab ikut pindah sementara.
- Q: Kapan pengguna boleh memilih sendiri worker penerima tanpa menunggu saran Lead? → A: Kapan
  saja; saran Lead hanya bantuan.
- Q: Status apa saja yang bisa dimiliki sebuah tugas di MVP? → A: Antre, Dikerjakan, Terhambat
  (penerimanya kena limit atau error), dan Selesai. Tugas aktif berarti Dikerjakan atau Terhambat.
- Q: Bagaimana status "kena limit" sebuah agent dicabut, termasuk bila deteksinya salah? → A:
  Otomatis saat keluaran agent menunjukkan ia bekerja lagi, dan pengguna juga bisa mencabutnya
  manual.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Menjalankan beberapa agent dengan login terpisah (Priority: P1)

Pengguna membuat workspace dari folder repo dan folder vault, mendefinisikan 3 sampai 5 agent,
lalu membukanya. Setiap agent tampil di panelnya sendiri dengan nama masing-masing, menjalankan
opencode dengan akun sendiri, dan bekerja di salinan kerja sendiri. Login cukup dilakukan sekali.

**Why this priority**: Tanpa agent yang berjalan berdampingan dan terisolasi, tidak ada fitur
lain yang bisa dibuktikan (PRD A1 butir 1, A3 butir 1 dan 2).

**Independent Test**: Buka workspace dengan 3 agent, login tiap panel dengan akun berbeda, tutup
aplikasi, buka lagi, dan pastikan tiap panel masih memakai akunnya sendiri.

**Acceptance Scenarios**:

1. **Given** folder repo, folder vault, dan config dengan satu Lead, nama unik, serta path yang
   ada, **When** pengguna membuat dan membuka workspace, **Then** semua panel tampil dengan nama
   masing-masing.
2. **Given** config tanpa Lead, dengan dua Lead, nama ganda, atau path yang tidak ada, **When**
   pengguna membuka workspace, **Then** workspace tidak dijalankan dan kesalahannya disebutkan.
3. **Given** tiga agent sudah login dengan akun berbeda, **When** aplikasi ditutup lalu dibuka
   lagi, **Then** tiap agent masih memakai akunnya sendiri.
4. **Given** beberapa panel terbuka, **When** pengguna memindahkan fokus atau memperbesar satu
   panel, **Then** ketikan hanya masuk ke panel aktif dan isi panel mengikuti ukurannya.
5. **Given** config mencantumkan skills dan role sebuah agent, **When** agent dijalankan,
   **Then** skills dan instruksi role itu tersedia di profilnya.
6. **Given** profil agent sudah dibuat, **When** akun Windows lain mencoba membaca berkas auth
   atau data profil, **Then** akses ditolak.
7. **Given** repo yang `.gitignore`-nya belum mengecualikan berkas rahasia yang dikenal, **When**
   workspace disiapkan, **Then** pengecualian ditambahkan tanpa menghapus aturan yang ada.

---

### User Story 2 - Progres aman saat sebuah akun kena limit (Priority: P2)

Saat sebuah agent kena limit, aplikasi sendiri menyimpan progresnya, menulis catatan serah terima
ke vault, serta memberi tahu pengguna dan Lead, sehingga pekerjaan bisa diteruskan.

**Why this priority**: Ini masalah utama yang mendorong produk dan salah satu dari tiga hal yang
harus dibuktikan MVP (PRD A1 butir 3, A3 butir 5, C1).

**Independent Test**: Dengan satu worker yang punya perubahan belum di-commit, simulasikan limit,
lalu periksa snapshot, catatan serah terima, dan pemberitahuan. Pengujian ini tidak memerlukan
Lead bekerja.

**Acceptance Scenarios**:

1. **Given** worker dengan tugas aktif dan perubahan belum di-commit, **When** limit terdeteksi,
   **Then** snapshot tersimpan di `wip/<agent>/<task>` sementara branch, index, dan berkas kerja
   agent tidak berubah.
2. **Given** snapshot berhasil, **When** pengguna melihat pemberitahuan, **Then** teks "tersimpan"
   disertai hash commit.
3. **Given** penyimpanan gagal, **When** pengguna melihat pemberitahuan, **Then** tertulis bahwa
   progres belum tersimpan beserta alasannya.
4. **Given** agent yang limit tidak merespons, **When** catatan serah terima dibuat, **Then**
   catatan tetap tersusun dari fakta git dan sistem, dengan seluruh bagian pada FR-019.
5. **Given** ada perubahan pada berkas `.env`, berkas auth, atau berkas yang isinya cocok dengan
   pola private key atau token umum, **When** snapshot dibuat, **Then** berkas itu tidak ikut dan
   pengguna diberi tahu.
6. **Given** progres worker sudah tersimpan, **When** Lead menyarankan penerima dan pengguna
   menyetujui, **Then** tugas dialihkan dan penerima mulai dari hasil snapshot dan catatan serah
   terima.
7. **Given** agent sedang mengerjakan tugas, **When** selang checkpoint berkala tercapai,
   **Then** checkpoint baru tercatat dengan isi pada FR-016 dan snapshot tersimpan di
   `wip/<agent>/<task>`, sementara branch, index, dan berkas kerja agent tidak berubah.
8. **Given** Lead sudah menyarankan penerima, **When** pengguna belum menyetujui, **Then** tugas
   tidak dialihkan.
9. **Given** worker kena limit, dengan atau tanpa saran Lead, **When** pengguna memilih sendiri
   penerimanya, **Then** tugas dialihkan tanpa menunggu saran.
10. **Given** worker yang punya tugas aktif atau rolenya tidak boleh mengedit, **When** penerima
    disarankan atau dipilih, **Then** worker itu tidak bisa dijadikan penerima.
11. **Given** tugas sudah dialihkan, **When** penerima mengubah berkas di wilayah tanggung jawab
    agent asal sebelum tugas selesai, **Then** perubahan itu tidak ditandai sebagai pelanggaran.
12. **Given** tugas berstatus Dikerjakan, **When** penerimanya kena limit atau error, **Then**
    status tugas menjadi Terhambat, dan kembali Dikerjakan setelah dialihkan ke penerima baru.
13. **Given** sebuah langkah penyimpanan gagal, **When** pengguna membuka berkas log, **Then**
    kegagalan itu tercatat tanpa memuat rahasia.

---

### User Story 3 - Memberi perintah lewat Lead (Priority: P3)

Pengguna memberi satu perintah kepada Lead. Lead memecahnya menjadi tugas, menugaskannya ke
worker yang cocok, mengirim arahan, dan memantau hasilnya.

**Why this priority**: Membuktikan konsep satu pintu (PRD A1 butir 2, A3 butir 3). Penyimpanan
progres sudah berguna tanpa fitur ini, sedangkan koordinasi tanpa penyimpanan berisiko.

**Independent Test**: Dengan Lead dan dua worker, beri satu perintah, lalu pastikan tugas dibuat,
ditugaskan, dan arahannya sampai ke worker serta tercatat.

**Acceptance Scenarios**:

1. **Given** Lead dan dua worker aktif, **When** pengguna memberi satu perintah ke Lead, **Then**
   Lead dapat membuat tugas dan menugaskannya, dan daftar tugas menampilkan penerimanya.
2. **Given** sebuah tugas sudah ditugaskan, **When** Lead mengirim arahan, **Then** arahan masuk
   ke panel worker tersebut dan tercatat.
3. **Given** sebuah worker, **When** worker mencoba memakai kemampuan kontrol milik Lead,
   **Then** permintaan itu ditolak.
4. **Given** Lead meminta kondisi worker atau checkpoint, **When** jawaban diberikan, **Then**
   jawaban memuat branch, commit terakhir, dan ringkasan perubahan.
5. **Given** panel worker, **When** pengguna mengambil alih, **Then** ketikan pengguna masuk ke
   panel itu dan arahan Lead ditahan sampai panel dilepas.
6. **Given** Lead diminta menggabungkan ke `main` atau mengubah daftar agent, **When** belum ada
   persetujuan pengguna, **Then** tidak ada perubahan yang terjadi.
7. **Given** Lead sudah memeriksa hasil worker, **When** Lead menandai tugas selesai, **Then**
   status tugas berubah menjadi selesai, checkpoint tercatat, dan perubahan di-commit di branch
   agent.

---

### User Story 4 - Melihat status semua agent (Priority: P4)

Pengguna melihat apakah tiap agent idle, bekerja, kena limit, atau error tanpa membuka panelnya.

**Why this priority**: Membuat pengguna cepat tahu agent mana yang perlu perhatian (PRD A3
butir 4).

**Independent Test**: Buat agent berada dalam tiap kondisi dan cocokkan tampilan statusnya.

**Acceptance Scenarios**:

1. **Given** beberapa agent aktif, **When** pengguna melihat daftar agent, **Then** tiap agent
   punya status berupa bentuk ikon dan label teks.
2. **Given** kondisi agent tidak bisa dipastikan, **When** status ditampilkan, **Then** tertulis
   "Tak terverifikasi", bukan "Idle".
3. **Given** worker mengubah berkas di luar wilayah tanggung jawabnya, **When** perubahan
   terdeteksi, **Then** pelanggaran ditandai beserta berkasnya.
4. **Given** teks pemberitahuan limit berubah, **When** pengguna memperbarui pola pengenal dan
   membuka ulang workspace, **Then** limit dikenali tanpa membuat ulang aplikasi.
5. **Given** agent berstatus kena limit, **When** keluarannya menunjukkan ia bekerja lagi,
   **Then** status limit dicabut otomatis.
6. **Given** agent berstatus kena limit, **When** pengguna mencabutnya manual, **Then** status
   tampil "Tak terverifikasi" sampai ada sinyal baru.

---

### User Story 5 - Melanjutkan pekerjaan keesokan harinya (Priority: P5)

Pengguna membuka workspace lagi, berkata "lanjutkan", dan Lead membaca catatan serta kondisi git
sebelum membagi tugas.

**Why this priority**: Menghemat waktu menyusun ulang konteks (PRD A1 butir 4, A3 butir 6).
Bergantung pada penyimpanan progres dan Lead.

**Independent Test**: Tutup aplikasi dengan tugas belum selesai, buka lagi, minta Lead
melanjutkan, dan periksa bahwa tugas serta catatan serah terima dipakai.

**Acceptance Scenarios**:

1. **Given** aplikasi ditutup paksa saat ada tugas berjalan, **When** dibuka lagi, **Then** agent,
   tugas, pesan, dan checkpoint pulih, dan status agent tampil "Tak terverifikasi" sampai ada
   sinyal baru.
2. **Given** ada catatan serah terima, **When** pengguna meminta Lead melanjutkan, **Then** Lead
   membaca catatan dan kondisi git sebelum membagi tugas.

---

### User Story 6 - Membaca catatan project di Obsidian (Priority: P6)

Pengguna membuka vault dan melihat ringkasan, keputusan, dan catatan serah terima project.

**Why this priority**: Catatan membantu pengguna memeriksa pekerjaan di luar aplikasi (PRD A3
butir 7).

**Independent Test**: Setelah Lead menulis catatan dan satu serah terima terjadi, buka berkasnya
di vault.

**Acceptance Scenarios**:

1. **Given** Lead menulis ringkasan atau keputusan, **When** pengguna membuka vault, **Then**
   catatan tersebut ada sebagai berkas markdown yang terbaca.
2. **Given** vault tidak bisa ditulis, **When** aplikasi mencoba menulis, **Then** pengguna diberi
   tahu dan snapshot git yang sudah berhasil tetap dilaporkan tersimpan.

### Edge Cases

- Pemisahan login ternyata tidak bekerja di Windows: aplikasi tidak boleh menganggap agent
  terisolasi, dan rencana harus diubah sebelum lanjut (gerbang M0).
- Limit terjadi saat tidak ada perubahan berkas: checkpoint tetap tercatat dengan commit terakhir.
- Aplikasi ditutup paksa di tengah penyimpanan: langkah yang belum selesai tidak dianggap
  tersimpan.
- Berkas rahasia yang sudah terlanjur terlacak berubah: perubahannya tidak ikut, dan pengguna
  diperingatkan.
- Rahasia yang nama berkas dan isinya tidak cocok dengan pola mana pun tidak dijamin tertangkap.
- Tidak ada worker tanpa tugas aktif yang rolenya boleh mengedit: tugas tetap Terhambat dan
  menunggu, progres tetap tersimpan.
- Lead yang kena limit: progresnya disimpan seperti agent lain dan pengguna diberi tahu. MVP
  tidak mengangkat Lead pengganti. Tugas tidak bisa ditandai selesai sampai Lead pulih, tetapi
  checkpoint berkala tetap berjalan dan pengguna bisa mengalihkan tugas worker sendiri.
- Deteksi limit ternyata salah: snapshot yang sudah dibuat tidak mengubah pekerjaan agent, dan
  status limit bisa dicabut.
- Agent pulih setelah tugasnya dialihkan: tugas tetap pada penerima baru.
- Tidak ada perubahan sejak snapshot terakhir: checkpoint tetap tercatat tanpa snapshot baru.
- Agent punya perubahan tetapi tidak punya tugas aktif: snapshot disimpan di
  `wip/<agent>/tanpa-tugas`.
- Commit gagal saat tugas ditandai selesai: pengguna diberi tahu bahwa progres belum tersimpan.
- Lead mengirim arahan saat pengguna sedang mengetik di panel worker: kedua teks tidak boleh
  tercampur.
- Proses agent berhenti sendiri: status menjadi error dan progres terakhir tetap tersedia.
- Repo punya perubahan belum di-commit saat workspace pertama dibuat: perubahan pengguna tidak
  diubah.

## Requirements *(mandatory)*

### Functional Requirements

Rujukan dalam kurung menunjuk PRD atau constitution.

**Workspace dan agent**

- **FR-001**: Pengguna MUST dapat membuat workspace dari sebuah folder repo dan sebuah folder
  vault. (PRD A2 butir 1)
- **FR-002**: Sistem MUST membaca daftar agent (nama, role, fokus, wilayah tanggung jawab,
  skills, model) dari berkas config dan menolak config yang tidak memenuhi: tepat satu Lead,
  nama unik, dan semua path ada. (F-01, PRD A2 butir 2)
- **FR-003**: Setiap agent MUST menjalankan opencode dengan profil login dan config sendiri yang
  bertahan antar sesi. (F-02)
- **FR-004**: Setiap agent MUST punya salinan kerja dan branch git sendiri. (F-02, PRD A2
  butir 5)
- **FR-005**: Skills dan instruksi role sesuai config MUST tersedia di profil agent saat agent
  dijalankan. (F-13)

**Antarmuka**

- **FR-006**: Pengguna MUST dapat melihat panel dalam bentuk grid, memindahkan fokus, dan
  memperbesar satu panel. Ketikan diteruskan ke panel aktif dan perubahan ukuran diteruskan ke
  agent. (F-03, PRD A2 butir 4)
- **FR-007**: Pengguna MUST dapat memantau dan mengambil alih panel worker. (Constitution IV)
- **FR-008**: Sistem MUST menentukan status idle, bekerja, kena limit, atau error dari keluaran
  agent, dan pola pengenalnya MUST bisa diperbarui tanpa membuat ulang aplikasi. (F-04, PRD C7)
- **FR-009**: Status MUST dibedakan dengan bentuk ikon dan label teks. Status yang tidak pasti
  MUST tampil sebagai "Tak terverifikasi". (Constitution VI)
- **FR-030**: Status kena limit MUST dicabut otomatis saat keluaran agent menunjukkan ia bekerja
  lagi, dan pengguna MUST dapat mencabutnya manual. Setelah dicabut manual, status tampil "Tak
  terverifikasi" sampai ada sinyal baru. (F-04, Constitution VI)
- **FR-010**: Sistem MUST menandai perubahan berkas worker di luar wilayah tanggung jawabnya.
  Wilayah yang dipinjam lewat pengalihan tugas (FR-022) dihitung sebagai wilayah tanggung
  jawabnya. (F-11)

**Lead dan koordinasi**

- **FR-011**: Lead MUST dapat melihat daftar agent, membuat, menugaskan, melihat, dan menandai
  selesai tugas, melihat status worker, mengirim arahan ke worker, membaca checkpoint dan catatan
  serah terima, serta menulis catatan ke vault. (PRD A2 butir 6, C4; kemampuan menandai selesai
  adalah keputusan pemilik proyek)
- **FR-012**: Kemampuan kontrol pada FR-011 MUST hanya tersedia bagi Lead. (F-09)
- **FR-013**: Informasi status worker dan checkpoint untuk Lead MUST memuat branch, commit
  terakhir, dan ringkasan perubahan. (PRD A1 butir 4)
- **FR-014**: Arahan Lead ke worker MUST disampaikan lewat aplikasi dan dicatat. (F-10)
- **FR-029**: Setiap tugas MUST berstatus Antre, Dikerjakan, Terhambat, atau Selesai. Tugas baru
  berstatus Antre. Sistem mengubahnya menjadi Dikerjakan saat ditugaskan atau dialihkan, menjadi
  Terhambat saat penerimanya kena limit atau error, dan kembali Dikerjakan saat penerima itu
  pulih. Hanya Lead yang menandainya Selesai. Tugas aktif adalah tugas berstatus Dikerjakan atau
  Terhambat. (PRD C3, C4)

**Checkpoint, limit, dan serah terima**

- **FR-015**: Sistem MUST membuat checkpoint saat Lead menandai tugas selesai, saat limit
  terdeteksi, dan secara berkala. Lead menandai tugas selesai setelah memeriksa hasil worker.
  (F-05)
- **FR-016**: Checkpoint MUST memuat branch, hash commit terakhir, ringkasan perubahan, tugas
  aktif, dan alasan. (F-06)
- **FR-017**: Saat limit terdeteksi, sistem MUST menyimpan snapshot ke `wip/<agent>/<task>` tanpa
  mengubah branch, index, atau berkas kerja agent, menulis catatan serah terima ke vault, dan
  memberi tahu pengguna serta Lead. (F-07, Constitution II)
- **FR-018**: Sistem MUST meminta ringkasan serah terima kepada agent bila agent masih merespons.
  Bila tidak, catatan MUST disusun dari fakta git dan sistem. Ringkasan agent hanya tambahan.
  (F-08, Constitution I)
- **FR-019**: Catatan serah terima MUST memuat tugas, agent, branch, commit terakhir, alasan,
  serta bagian Selesai, Belum, Langkah berikut, dan Catatan dan keputusan. (PRD C2)
- **FR-020**: Deteksi limit, snapshot, checkpoint, commit, dan pemindahan tugas MUST dijalankan
  oleh aplikasi dan tetap berjalan saat tidak ada agent yang merespons. (Constitution I)
- **FR-021**: Sistem MUST melaporkan setiap langkah penyimpanan yang gagal dan MUST menampilkan
  "tersimpan" hanya setelah ada hash commit. (Constitution II, VI)
- **FR-022**: Setelah worker kena limit, pekerjaannya MUST dapat dialihkan ke worker lain dari
  hasil snapshot, atau ditunggu sampai agent pulih. Tugas MUST NOT dialihkan tanpa persetujuan
  atau pilihan pengguna. Lead dapat menyarankan penerima, dan pengguna MUST dapat menyetujui
  saran itu atau memilih sendiri kapan saja.
  Penerima MUST worker tanpa tugas aktif yang rolenya boleh mengedit. Wilayah tanggung jawab
  agent asal berlaku juga bagi penerima sampai tugas itu selesai. (PRD C1 butir 6 dan 7,
  Constitution I)
- **FR-023**: Saat tugas ditandai selesai, sistem MUST membuat commit di branch agent. Pada
  setiap checkpoint berkala, sistem MUST menyimpan snapshot ke `wip/<agent>/<task>` tanpa
  mengubah branch, index, atau berkas kerja agent. Sistem MUST NOT membuat commit otomatis di
  branch agent di luar saat tugas selesai. (PRD A2 butir 9, Constitution II)

**Keamanan dan ketahanan**

- **FR-024**: Sistem MUST mengenali rahasia dari nama berkas (`.env`, berkas auth, berkas kunci)
  dan dari pola isi untuk private key serta format token yang umum. Berkas yang dikenali MUST NOT
  masuk commit mana pun, dan teks yang cocok dengan pola MUST NOT ditulis ke log, vault, atau
  pesan antar agent. Berkas yang dikecualikan MUST diberitahukan. (F-12, Constitution V)
- **FR-025**: Berkas auth dan data profil MUST hanya bisa dibaca akun Windows pengguna.
  (PRD A5)
- **FR-031**: Sistem MUST menambahkan pengecualian untuk berkas rahasia yang dikenal ke
  `.gitignore` secara otomatis, tanpa menghapus aturan yang sudah ada. (PRD bagian 6 dan C7)
- **FR-032**: Sistem MUST mencatat kejadian dan kegagalan ke berkas log tanpa memuat rahasia.
  (PRD bagian 6, Constitution V)
- **FR-026**: Agent, tugas, pesan, dan checkpoint MUST tersimpan dan pulih saat aplikasi dibuka
  ulang, termasuk setelah ditutup paksa. (F-14)
- **FR-027**: Sistem MUST NOT melakukan merge ke `main`, push paksa, penghapusan salinan kerja,
  atau perubahan daftar agent tanpa persetujuan pengguna. (Constitution IV)
- **FR-028**: Catatan project di vault MUST berupa berkas markdown yang bisa dibaca di Obsidian.
  (PRD A2, A3 butir 7)

### Key Entities *(include if feature involves data)*

- **Workspace**: satu project; menghubungkan repo, vault, daftar agent, dan papan tugas.
- **Agent**: satu panel opencode; punya nama, role, fokus, wilayah tanggung jawab, skills, model,
  profil, salinan kerja, dan status.
- **Role**: templat instruksi, skills, dan izin (Lead, Coder, Reviewer, Tester, Docs).
- **Tugas**: judul, deskripsi, status (lihat FR-029), penerima, dan ketergantungan.
- **Pesan**: arahan dari satu pihak ke pihak lain beserta waktunya.
- **Checkpoint**: catatan progres satu agent untuk satu tugas: branch, commit, alasan, waktu, dan
  tautan serah terima.
- **Serah terima**: dokumen di vault untuk melanjutkan tugas.
- **Status limit**: agent yang terkena, waktu terdeteksi, dan perkiraan waktu pulih bila
  diketahui.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 3 agent berjalan bersamaan minimal 2 jam tanpa aplikasi crash. (PRD A1)
- **SC-002**: Dengan 3 akun berbeda dan 5 kali buka-tutup aplikasi, tidak ada satu pun login
  yang tertimpa atau tertukar. (PRD A1)
- **SC-003**: Dalam 10 dari 10 simulasi limit, progres tersimpan, catatan serah terima ada, dan
  worker lain dapat melanjutkan tanpa pengguna menjelaskan ulang tugasnya. (PRD A1)
- **SC-004**: Dalam uji dengan rahasia yang sengaja ditanam, baik yang dikenali dari nama berkas
  maupun dari pola isi yang didukung, tidak ada satu pun yang masuk commit, log, vault, atau
  pesan. (F-12)
- **SC-005**: Setelah tutup paksa pada setiap langkah penyimpanan, semua data yang sudah
  dilaporkan tersimpan dapat dipulihkan, dan tidak ada pemberitahuan "tersimpan" yang keliru.
  (F-14)
- **SC-006**: Saat diminta "lanjutkan project", Lead membaca catatan vault dan kondisi git sebelum
  membagi tugas pada setiap uji. (PRD A1)
- **SC-007**: Dengan 5 agent, pemakaian memori aplikasi di luar proses agent di bawah 200 MB.
  (PRD A5)
- **SC-008**: Saat 5 panel mengeluarkan teks bersamaan, perpindahan fokus dan ketikan terlihat
  dalam 200 milidetik. (PRD A5)
- **SC-009**: Pengguna dapat mengetahui status semua agent dari satu tampilan tanpa membuka panel
  satu per satu. (PRD A3 butir 4)

## Assumptions

**Belum diuji, harus dibuktikan di M0 sebelum M1** (Constitution VII)

- Login opencode bisa dipisahkan per agent di Windows.
- opencode bisa dijalankan di panel aplikasi, native atau lewat WSL.
- Status dan limit bisa dikenali dari keluaran layar. Ketersediaan server atau API opencode belum
  diketahui.

**Lingkungan**

- Windows 10 versi 1809 ke atas atau Windows 11, x86_64.
- opencode dan git sudah terpasang, dan semua akun sah dimiliki serta diizinkan penyedia.
- Satu pengguna, satu laptop, 2 sampai 5 agent.

**Nilai bawaan yang diusulkan** (tidak ditetapkan PRD)

- Checkpoint berkala tiap 10 menit, bisa diubah di config.
- Daftar agent termasuk kemampuan Lead di MVP (PRD A2 dan C4 berbeda; mengikuti C4).
- Fakta git untuk Lead disertakan pada status worker dan checkpoint, karena kemampuan status git
  tersendiri baru ada di versi Full.
- Arahan Lead ditahan selama pengguna mengambil alih panel worker.
- Tugas yang sudah dialihkan tidak kembali ke agent asal saat agent itu pulih.
- Wilayah tanggung jawab yang dipinjam saat pengalihan berakhir ketika tugas selesai.
- Tugas Terhambat kembali Dikerjakan bila penerima lamanya pulih sebelum dialihkan.
- Tidak ada snapshot baru bila tidak ada perubahan, dan agent tanpa tugas aktif memakai
  `wip/<agent>/tanpa-tugas`.
- Angka 10 simulasi (SC-003), 5 kali buka-tutup (SC-002), dan 200 milidetik (SC-008) adalah
  target uji usulan.

**Keputusan pemilik proyek** (2026-11-27), dan bagian PRD yang perlu disesuaikan

- Lead yang menandai tugas selesai. PRD A2 butir 6 dan C4 belum memuat kemampuan ini.
- Titik aman: commit di branch agent saat tugas selesai, ditambah snapshot `wip` pada tiap
  checkpoint berkala. PRD A2 butir 9 belum mendefinisikan titik aman.
- Pengalihan saat limit: Lead menyarankan dan pengguna memutuskan. Pengguna boleh memilih sendiri
  kapan saja. PRD C1 butir 6 ("Lead ... memilih") perlu disesuaikan.
- Status tugas MVP ada empat. DESIGN.md §9.4 dan mockup papan tugas memuat enam status, jadi
  DESIGN.md perlu menandai Ditugaskan dan Review sebagai bagian versi Full.

**Di luar cakupan MVP** (PRD A2)

- GUI native, push GitHub otomatis, rotasi otomatis penuh, promote Lead, auto-update, dan
  installer.
- Wizard tambah agent, dashboard, papan tugas visual, dan penampil diff.
