# Feature Specification: Handoff Antar-Akun dan Tab Claude Web

**Feature Branch**: `002-handoff-antar-akun`

**Created**: 2026-12-06

**Status**: Draft

**Input**: User description: "Saat satu akun kena limit, progres sudah tersimpan di vault Obsidian,
graphify, dan GitHub. Pengguna memakai akun lain (termasuk akun claude.ai) dengan menempel prompt
sebagai perintah: akun itu membaca progres dan tujuan, melanjutkan, lalu menyimpan ke repo GitHub
yang sama. Bukan otomatis. CORA menjadi workspace dengan tab opencode dan tab Claude, dan fitur
opencode tidak terganggu." Sesuai PRD B2 (H-01 sampai H-06), C10, dan tunduk pada
`.specify/memory/constitution.md` v1.0.1.

**Catatan urutan**: Fitur ini bagian versi Full (PRD B6, fase F10). Menurut Constitution VII,
pengembangannya tidak dimulai sebelum seluruh kriteria sukses MVP (`001-cora-mvp`) tercapai.
Spesifikasi ini ditulis lebih awal agar keputusan terbuka tercatat.

## Clarifications

Belum ada sesi klarifikasi. Tiga hal yang masih terbuka ditandai pada FR-014, FR-015, dan
Assumptions, dan merujuk PRD C8 butir 6 sampai 8.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Paket handoff tersusun saat akun kena limit (Priority: P1)

Saat pengguna menandai sebuah akun kena limit, core menyusun satu paket handoff dari fakta git dan
sistem sehingga akun lain dapat melanjutkan tanpa penjelasan ulang.

**Why this priority**: Tanpa paket yang lengkap, alur pengambilalihan tidak punya bahan. Bagian ini
juga yang paling mudah diuji tanpa akun web (PRD B2 H-02, C10).

**Independent Test**: Dengan satu tugas yang punya perubahan belum di-commit, tekan "Kena limit",
lalu periksa isi `HANDOFF.md`, ukurannya, dan ada tidaknya secret. Tidak memerlukan akun web.

**Acceptance Scenarios**:

1. **Given** tugas aktif dengan perubahan belum di-commit, **When** pengguna menandai akun kena
   limit, **Then** snapshot tersimpan di `wip/<agent>/<task>` dan `HANDOFF.md` tersusun dengan
   semua bagian pada FR-003.
2. **Given** agent asal tidak merespons, **When** paket disusun, **Then** paket tetap lengkap dari
   fakta git dan sistem, dengan ringkasan LLM ditandai kosong.
3. **Given** ada berkas `.env`, berkas auth, atau isi yang cocok pola private key atau token,
   **When** paket disusun, **Then** berkas itu tidak ikut dan pengguna diberi tahu.
4. **Given** ukuran isi melebihi batas FR-004, **When** paket disusun, **Then** `File relevan` dan
   `Ringkasan peta kode` dipangkas dengan penanda jelas, bukan dipotong diam-diam.
5. **Given** penyusunan gagal, **When** pengguna melihat pemberitahuan, **Then** tertulis bahwa
   paket belum tersimpan beserta alasannya.

---

### User Story 2 - Mengambil alih di akun lain lewat prompt (Priority: P2)

Pengguna menyalin satu prompt dari CORA dan menempelkannya sendiri ke akun pengganti, yang lalu
membaca paket handoff dan melanjutkan tugas.

**Why this priority**: Inilah inti permintaan: perintah berupa prompt, digerakkan manusia (PRD B2
H-03, B3 butir 8).

**Independent Test**: Salin prompt untuk satu paket handoff, tempel ke sesi AI mana pun, lalu
periksa bahwa prompt berisi semua bagian FR-006 dan tidak memuat secret.

**Acceptance Scenarios**:

1. **Given** paket handoff tersedia, **When** pengguna menekan "Salin prompt pengambilalihan",
   **Then** teks tersalin ke clipboard dan terisi dari templat PRD C10.
2. **Given** prompt tersalin, **When** diperiksa, **Then** memuat repo, branch kerja, nomor tugas,
   aturan kerja, dan petunjuk format hasil sesuai mode aktif.
3. **Given** pengguna menyalin prompt, **When** CORA mencatat peristiwa itu, **Then** yang tercatat
   hanya waktu dan tugas, bukan isi prompt.
4. **Given** CORA berjalan, **When** pengguna belum menempel apa pun ke akun lain, **Then** CORA
   tidak mengirim apa pun ke akun mana pun.

---

### User Story 3 - Hasil akun pengganti disimpan ke repo (Mode A) (Priority: P3)

Pengguna menempelkan hasil akun pengganti (patch atau berkas lengkap) ke CORA, lalu core
memeriksa, menerapkan, commit, dan push dengan kredensial lokal.

**Why this priority**: Satu-satunya jalur penyimpanan yang sesuai Constitution V tanpa
pengecualian (PRD B2 H-05).

**Independent Test**: Tempel patch yang sah dan patch yang memuat secret; periksa bahwa yang sah
masuk ke branch kerja dan yang memuat secret ditolak.

**Acceptance Scenarios**:

1. **Given** patch sah, **When** pengguna menempelkan ke "Terima hasil", **Then** core
   menerapkannya ke `work/<akun>-<tugas>`, commit, dan push dengan kredensial lokal.
2. **Given** patch tidak bisa diterapkan, **When** diperiksa, **Then** tidak ada perubahan pada
   repo dan pengguna diberi tahu alasannya.
3. **Given** hasil memuat secret, **When** diperiksa, **Then** hasil ditolak dan secret tidak
   masuk commit, log, vault, atau pesan.
4. **Given** branch tujuan adalah `main`, **When** pengguna mencoba menerima hasil, **Then**
   ditolak; penggabungan ke `main` hanya lewat persetujuan pengguna.
5. **Given** push gagal, **When** pengguna melihat pemberitahuan, **Then** tertulis bahwa hasil
   baru tersimpan lokal, bukan di GitHub.

---

### User Story 4 - Tab Claude Web per akun (Priority: P4)

Pengguna membuka beberapa tab claude.ai dengan profil terpisah dan memakainya sendiri, di samping
tab opencode.

**Why this priority**: Memberi tempat kerja di dalam CORA, tetapi alur handoff tetap berjalan
tanpa tab ini (pengguna bisa memakai browser biasa) (PRD B2 H-01).

**Independent Test**: Buka dua tab dengan dua akun, tutup dan buka lagi aplikasi, lalu periksa
bahwa login tidak tertukar dan tab opencode tidak berubah.

**Acceptance Scenarios**:

1. **Given** dua tab Claude Web, **When** pengguna login berbeda di masing-masing, **Then**
   cookie dan login tidak tercampur, termasuk setelah aplikasi ditutup dan dibuka.
2. **Given** tab Claude Web aktif, **When** aplikasi berjalan, **Then** core tidak menyuntik
   script, tidak mengirim input, dan tidak membaca isi halaman.
3. **Given** tab opencode dan tab Claude Web berdampingan, **When** salah satu ditutup atau error,
   **Then** yang lain tidak terpengaruh.
4. **Given** pengguna menekan "Kena limit" pada tab, **When** dikonfirmasi, **Then** status tab
   menjadi terhambat dan US1 berjalan; core tidak menentukan limit akun web sendiri.

---

### User Story 5 - Akun pengganti push sendiri (Mode B) (Priority: P5)

Akun pengganti clone dan push sendiri dari sandbox-nya ke branch kerja.

**Why this priority**: Paling nyaman bagi pengguna, tetapi menaruh kredensial GitHub di
lingkungan LLM sehingga bertentangan dengan Constitution V. Tidak dibangun sebelum ada keputusan
(PRD B2 H-06, C8 butir 6).

**Independent Test**: Tidak dapat ditetapkan sebelum keputusan pemilik proyek.

**Acceptance Scenarios**:

1. **Given** Mode B belum disetujui tertulis, **When** pengguna membuka pengaturan, **Then** mode
   ini tidak tersedia.
2. **Given** Mode B disetujui, **When** prompt disalin, **Then** prompt memakai petunjuk push
   mandiri dan hanya mengizinkan branch `work/*`.

---

### Edge Cases

- Akun pengganti ikut kena limit sebelum selesai: pengguna menandai "Kena limit" lagi dan paket
  baru disusun dari commit terakhir di `work/<akun>-<tugas>`.
- Dua akun mengerjakan tugas yang sama: tugas hanya punya satu pemilik di vault pada satu waktu,
  dan CORA memperingatkan bila ada branch kerja kedua untuk tugas yang sama.
- Hasil dari akun pengganti menyentuh berkas di luar wilayah tugas: CORA menandainya untuk ditinjau
  pengguna sebelum commit.
- Repo berubah di `main` sejak paket disusun: CORA memperingatkan bahwa `base_commit` tertinggal.
- Clipboard tidak tersedia: prompt ditampilkan agar bisa disalin manual.
- Tab Claude Web gagal dimuat (jaringan, komponen WebView tidak ada): tab opencode dan alur
  handoff lewat browser biasa tetap berfungsi.
- Pengguna menekan "Kena limit" dua kali: tidak ada paket ganda untuk checkpoint yang sama.

## Requirements *(mandatory)*

### Functional Requirements

Rujukan dalam kurung menunjuk PRD atau constitution.

**Paket handoff**

- **FR-001**: Pengguna MUST dapat menandai sebuah akun atau tab kena limit secara manual, dan
  tindakan itu memicu penyusunan paket handoff. (H-02)
- **FR-002**: Core MUST menyusun paket handoff dari fakta git dan sistem tanpa bergantung pada
  agent atau LLM mana pun. (Constitution I)
- **FR-003**: Paket MUST memuat: front matter (task, agent, from_account, branch_asal,
  branch_kerja, base_commit, repo, reason, created) serta bagian Tujuan, Selesai, Belum, Langkah
  berikut, File relevan, Ringkasan peta kode, Aturan kerja, dan Catatan dan keputusan. (PRD C10)
- **FR-004**: Ukuran paket MUST dibatasi oleh nilai di config (usulan awal 30 KB) dan pemangkasan
  MUST ditandai di dalam paket.
- **FR-005**: Paket MUST NOT memuat `.env`, berkas auth, atau isi yang cocok pola secret, dan
  secret MUST NOT masuk log, vault, atau pesan. (Constitution V)

**Prompt pengambilalihan**

- **FR-006**: Sistem MUST menyediakan prompt dari templat PRD C10 yang berisi repo, branch kerja,
  nomor tugas, aturan kerja, dan petunjuk format hasil sesuai mode aktif.
- **FR-007**: Sistem MUST NOT mengirim prompt atau isi apa pun ke akun web secara otomatis;
  pengguna yang menempelkannya. (PRD C9)
- **FR-008**: Templat prompt MUST dapat diubah pengguna lewat config tanpa membuat ulang
  aplikasi.

**Penerimaan hasil dan branch**

- **FR-009**: Akun pengganti MUST bekerja di branch `work/<akun>-<tugas>`; sistem MUST menolak
  menerapkan hasil ke `main`. (H-04, Constitution IV)
- **FR-010**: Pada Mode A, core MUST memeriksa hasil, memindai secret, menerapkannya ke branch
  kerja, commit, dan push dengan kredensial lokal. (H-05, Constitution V)
- **FR-011**: Hasil yang tidak dapat diterapkan atau memuat secret MUST ditolak tanpa mengubah
  repo, dengan alasan yang terbaca pengguna.
- **FR-012**: Pesan "tersimpan" MUST hanya muncul setelah commit dan, bila berlaku, push benar-benar
  berhasil. (Constitution VI)

**Tab Claude Web**

- **FR-013**: Tab Claude Web MUST memakai profil terpisah per akun dan MUST NOT menyuntik script,
  mengirim input, atau membaca isi halaman. (H-01)
- **FR-014**: [NEEDS CLARIFICATION: apakah Mode B (H-06) diizinkan lewat pengecualian atau
  amandemen Constitution V? Tanpa jawaban, Mode B tidak dibangun dan FR ini tidak berlaku.]
- **FR-015**: [NEEDS CLARIFICATION: apakah proses WebView tertanam dihitung dalam batas memori
  200 MB di luar proses opencode? Memengaruhi apakah tab Claude Web masuk anggaran memori.]
- **FR-016**: Fitur ini MUST NOT mengubah perilaku agent opencode, roster, atau alur checkpoint
  MVP; kegagalan tab Claude Web MUST NOT memengaruhi tab opencode.

### Key Entities *(include if feature involves data)*

- **Paket handoff**: `HANDOFF.md` dengan front matter dan bagian pada FR-003; terkait satu tugas
  dan satu branch kerja.
- **Prompt pengambilalihan**: teks hasil templat dan paket handoff; tidak disimpan isinya.
- **Sesi akun web**: satu tab Claude Web dengan nama akun, profil terpisah, dan status
  (siap, terhambat).
- **Hasil terima**: patch atau berkas lengkap yang ditempel pengguna beserta hasil pemeriksaan dan
  commit yang dihasilkan.
- **Pemilik tugas**: akun yang sedang memegang tugas pada satu waktu.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Dalam 10 dari 10 simulasi "Kena limit", paket handoff tersusun lengkap sesuai FR-003
  tanpa agent asal merespons. (target uji usulan)
- **SC-002**: Dalam uji dengan secret yang sengaja ditanam, tidak ada satu pun yang masuk paket,
  prompt, commit, log, vault, atau pesan.
- **SC-003**: Dalam 10 dari 10 uji, tidak ada hasil yang diterapkan ke `main`.
- **SC-004**: Dengan dua tab Claude Web dan lima kali buka-tutup aplikasi, tidak ada login yang
  tertimpa atau tertukar. (target uji usulan)
- **SC-005**: Pengguna dapat memperoleh prompt siap tempel dalam 3 langkah atau kurang sejak
  menandai limit. (target uji usulan)
- **SC-006**: Dalam uji dengan satu akun pengganti nyata, tugas dapat dilanjutkan tanpa pengguna
  menjelaskan ulang tujuan, pada minimal 8 dari 10 percobaan. (target uji usulan; bergantung
  Assumptions)
- **SC-007**: Selama tab Claude Web terbuka atau gagal, perilaku semua panel opencode tidak
  berubah pada seluruh tes regresi MVP.

## Assumptions

**Belum diuji, harus dibuktikan sebelum fase F10** (Constitution VII)

- Sandbox akun claude.ai yang dipakai dapat clone, membaca, dan (khusus Mode B) push ke repo,
  dengan akses jaringan ke GitHub yang tersedia. Pemilik proyek melaporkan hal ini berhasil dalam
  beberapa percobaan sendiri, tetapi belum diverifikasi di bawah alur CORA dan belum diketahui
  untuk akun gratis.
- Komponen WebView untuk Windows tersedia dan dapat dipisahkan profilnya per tab.
- Akun pengganti dapat mengikuti format hasil pada prompt dengan cukup konsisten.
- Batas panjang percakapan dan unggahan akun gratis cukup untuk ukuran paket pada FR-004.

**Lingkungan**

- Semua akun sah dimiliki pengguna dan diizinkan penyedia. Fitur ini tidak dipromosikan sebagai
  cara menghindari batas pemakaian. (Constitution, Batasan Proyek)
- Vault Obsidian dan hasil graphify sudah ada di repo atau vault; graphify dijalankan di sisi
  CORA, bukan oleh akun web.

**Nilai bawaan yang diusulkan** (tidak ditetapkan PRD)

- Batas ukuran paket 30 KB (FR-004).
- Nama branch kerja `work/<akun>-<tugas>`.
- Mode A sebagai satu-satunya mode sampai ada keputusan soal Mode B.
- Peristiwa penyalinan prompt hanya mencatat waktu dan tugas.

**Pemeriksaan terhadap Constitution** (wajib pada rencana; ringkasan awal)

- I (kode, bukan LLM): terpenuhi, paket disusun core (FR-002).
- II (progres tidak hilang): terpenuhi, snapshot `wip` dan commit sering pada akun pengganti.
- IV (manusia memutuskan): terpenuhi, tidak ada push ke `main` dan tidak ada pengiriman otomatis.
- V (rahasia): terpenuhi pada Mode A; **bertentangan pada Mode B**, ditahan sampai ada keputusan
  tertulis (FR-014).
- VII (buktikan dulu): fitur menunggu MVP lulus dan spike sandbox akun web.

**Di luar cakupan**

- Otomasi pengiriman, pembacaan halaman, atau pengendalian akun web oleh CORA.
- Rotasi akun otomatis dan pendeteksian limit akun web otomatis.
- Penggunaan API key Claude (dapat menjadi fitur terpisah).
- Menjalankan Claude Code CLI dengan akun gratis (tidak tersedia untuk paket tersebut).
