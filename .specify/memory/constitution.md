# TeamDeck Constitution

## Core Principles

### I. Yang Pasti Dikerjakan Kode, Penalaran Dikerjakan LLM

- Deteksi limit, snapshot, checkpoint, commit, push, dan pemindahan tugas MUST dijalankan
  oleh core Rust.
- Alur tersebut MUST tetap berjalan ketika LLM atau agent mana pun tidak merespons.
- Ringkasan handoff dari LLM MUST diperlakukan sebagai tambahan atas fakta git dan sistem,
  bukan penggantinya.

Alasan: akun bisa kena limit kapan saja, jadi penyelamatan progres tidak boleh bergantung
pada agent yang sedang gagal. Sumber: PRD §4.1, C7, C9, F-08.

### II. Progres Tidak Boleh Hilang

- Seluruh state (agent, tugas, pesan, checkpoint) MUST tersimpan di SQLite dan pulih setelah
  aplikasi ditutup paksa.
- Checkpoint MUST dibuat saat tugas selesai, saat limit terdeteksi, dan secara berkala.
- Saat limit, core MUST menyimpan commit WIP ke `wip/<agent>/<task>`, menulis handoff ke
  vault, dan memberi tahu Lead.
- Snapshot WIP MUST NOT mengubah branch, index, atau berkas kerja milik agent.
- Kegagalan di satu langkah penyimpanan MUST dilaporkan dan MUST NOT dianggap berhasil.

Alasan: melanjutkan pekerjaan tanpa kehilangan konteks adalah tujuan utama produk.
Sumber: PRD §4.4, A5, F-05 sampai F-07, F-14; DESIGN §7.

### III. Isolasi per Agent

- Setiap agent MUST punya profil login, folder config, git worktree, dan branch sendiri.
- Tool kontrol MCP MUST hanya diberikan kepada Lead, dan satu workspace MUST punya tepat
  satu Lead.
- Perubahan file di luar pola `owns` MUST ditandai kepada pengguna.

Alasan: agent tidak boleh saling menimpa login atau pekerjaan. Sumber: PRD §4.3, F-01,
F-02, F-09, F-11.

### IV. Satu Pintu, Manusia Memutuskan

- Pengguna memberi perintah lewat Lead. Panel worker MUST bisa dipantau dan diambil alih.
- Merge ke `main`, penambahan akun, perubahan roster, push paksa, dan penghapusan worktree
  MUST menunggu persetujuan pengguna, pada versi mana pun fitur itu tersedia.
- Pesan dari Lead ke worker MUST tercatat.

Alasan: tindakan yang berisiko atau sulit dibatalkan tetap berada di tangan pengguna.
Sumber: PRD §4.2, §4.5, B5, C4, F-10.

### V. Rahasia Tidak Pernah Keluar

- `.env`, berkas auth, dan secret umum MUST NOT masuk commit mana pun, termasuk commit WIP.
  Aturan ini berlaku di atas kalimat "commit semua perubahan" pada PRD C1.
- Berkas auth dan data profil MUST hanya bisa dibaca akun Windows pengguna.
- Secret MUST NOT ditulis ke log, vault, atau pesan antar agent.
- Kredensial push GitHub MUST NOT melewati LLM.

Alasan: satu secret yang ter-push sulit ditarik kembali. Sumber: PRD A5, F-12, B2, C7.

### VI. UI Tidak Mengklaim Lebih

- Teks "tersimpan" MUST hanya tampil setelah core punya hash commit. Teks "ter-push" MUST
  hanya tampil setelah remote menerima.
- Status agent yang tidak bisa dipastikan MUST ditampilkan sebagai "Tak terverifikasi",
  bukan "Idle".
- Status MUST dibedakan dengan bentuk ikon dan label teks, bukan warna saja.

Alasan: pengguna mengambil keputusan dari tampilan ini. Sumber: DESIGN §1, §6, §7.1.

### VII. Buktikan Dulu, Baru Kunci

- Asumsi teknis pada spike M0 (ConPTY, pemisahan login lewat XDG di Windows, native atau
  WSL, API opencode) MUST diverifikasi dan keputusannya ditulis sebelum M1 dimulai.
- Pengembangan versi Full MUST NOT dimulai sebelum seluruh kriteria sukses MVP tercapai.
- Hal yang belum diuji MUST ditandai sebagai asumsi di spesifikasi dan rencana.

Alasan: jika pemisahan login gagal, inti konsep gagal. Sumber: PRD A1, A7, C7, C8.

## Batasan Proyek

- Platform: Windows 10 versi 1809 ke atas dan Windows 11, x86_64. Bahasa: Rust.
- Core MUST terpisah dari UI agar GUI versi Full memakai core yang sama.
- Cakupan MVP mengikuti PRD A2. GUI native, push GitHub otomatis, rotasi otomatis penuh,
  promote Lead, auto-update, dan installer MUST NOT dikerjakan dalam MVP.
- Pemakaian memori aplikasi di luar proses opencode MUST di bawah 200 MB untuk 5 agent.
- Aplikasi MUST tetap responsif saat 5 panel menghasilkan output bersamaan.
- Akun yang dipakai MUST sah dimiliki dan diizinkan penyedia. TeamDeck MUST NOT
  dipromosikan sebagai cara menghindari batas pemakaian.
- Dari Orca hanya pola tata letak dan interaksi yang dipinjam. Logo, maskot, dan ikonnya
  MUST NOT dipakai, dan kode yang disalin MUST menyertakan pemberitahuan lisensi.

## Alur Kerja dan Gerbang Mutu

- Urutan kerja: spesifikasi, klarifikasi, rencana, tugas, analisis konsistensi, lalu
  implementasi. Setiap hasil ditinjau pemilik proyek sebelum lanjut.
- Spesifikasi dan tugas MVP MUST merujuk ID kebutuhan PRD (F-01 sampai F-14).
- Pertanyaan terbuka yang memengaruhi sebuah rencana MUST dijawab atau dicatat sebagai
  asumsi sebelum tugasnya dibuat.
- Jalur checkpoint, commit, penyaringan secret, dan pemulihan state MUST punya tes
  otomatis, termasuk simulasi kegagalan dan tutup paksa.
- Perubahan MUST masuk ke `main` lewat pull request.

## Governance

- Constitution ini mengalahkan dokumen dan kebiasaan lain. Jika bertentangan dengan PRD atau
  DESIGN, pertentangannya MUST dicatat dan dokumen yang salah diperbarui.
- Amandemen MUST lewat pull request yang menjelaskan alasan dan dampaknya, dan disetujui
  pemilik proyek.
- Versi memakai semantic versioning: MAJOR untuk prinsip yang dihapus atau didefinisikan
  ulang, MINOR untuk prinsip atau bagian baru, PATCH untuk perbaikan kata.
- Setiap rencana MUST memuat pemeriksaan terhadap prinsip di atas. Pelanggaran MUST
  dihilangkan atau dijustifikasi tertulis dan disetujui sebelum implementasi.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): menunggu persetujuan | **Last Amended**: 2026-11-27
