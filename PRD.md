# PRD CORA — Workspace Tim Agent opencode

Draf 0.1 · 26 November 2026 · Target: Windows · Bahasa implementasi: Rust · Nama: **CORA**

## 1. Ringkasan

CORA adalah aplikasi native Windows yang menampilkan satu workspace berisi beberapa panel terminal. Tiap panel menjalankan **opencode** dengan **akun/login sendiri**, nama sendiri, role sendiri, dan skills sendiri. Satu akun berperan sebagai **Lead**: ia satu-satunya tempat pengguna memberi perintah, memecah tugas, mengarahkan worker, menyimpan memori di vault Obsidian, serta mencatat progres dan commit ke git/GitHub. Bagian yang harus pasti (deteksi limit, checkpoint, commit, push) dikerjakan oleh **core Rust**, bukan oleh LLM, sehingga progres tetap aman walaupun sebuah akun kena limit.

Dokumen ini memuat dua versi: **MVP** (membuktikan konsep inti secepat mungkin) dan **Full Production** (siap dipakai harian dan didistribusikan).

## 2. Masalah dan tujuan

**Masalah**

- Model gratis punya batas pemakaian, sehingga satu akun sering berhenti di tengah pekerjaan.
- Menjalankan beberapa opencode manual di banyak terminal berarti konteks tercecer, tugas tumpang tindih, dan progres hilang saat limit.
- Melanjutkan project di hari berikutnya sulit tanpa catatan yang rapi.

**Tujuan**

1. Satu laptop Windows menjalankan beberapa akun opencode sekaligus, masing-masing terisolasi.
2. Pengguna hanya berbicara dengan Lead; Lead membagi tugas ke worker.
3. Saat sebuah akun limit, progresnya tersimpan otomatis dan bisa dilanjutkan oleh akun lain atau esok hari tanpa kehilangan konteks.
4. Semua progres ter-commit di lokal dan GitHub dengan rapi.
5. Jumlah akun dan role fleksibel, tiap role punya skills dan permission sendiri.

**Bukan tujuan (untuk versi awal)**

- Bukan pengganti opencode; CORA membungkus dan mengoordinasikannya.
- Bukan layanan cloud multi-pengguna.
- Tidak menjamin cara menghindari batas penyedia; lihat bagian Risiko.

## 3. Pengguna dan asumsi

- Pengguna utama: developer individu atau tim kecil yang memakai opencode dengan beberapa akun yang memang mereka miliki.
- OS: **Windows 10 versi 1809 ke atas dan Windows 11** (butuh ConPTY). Hanya Windows pada tahap ini.
- opencode sudah terpasang dan berjalan di Windows. Apakah dijalankan native atau lewat WSL perlu dipastikan pada spike M0 (lihat Pertanyaan terbuka).
- Git terpasang; pengguna punya akun GitHub dengan SSH key atau token.
- Pengguna terbiasa dengan terminal.

## 4. Prinsip desain

1. **Yang pasti dikerjakan kode, yang butuh penalaran dikerjakan LLM.** Deteksi limit, snapshot, commit, push, dan pemindahan tugas dilakukan core Rust.
2. **Satu pintu interaksi.** Pengguna berbicara ke Lead; panel worker bisa dipantau dan diambil alih manual bila perlu.
3. **Isolasi per agent.** Profil login, folder config, worktree, dan branch terpisah.
4. **State tahan banting.** Semua state ada di SQLite dan vault, sehingga aplikasi atau agent bisa mati kapan saja tanpa kehilangan arah.
5. **Persetujuan manusia untuk hal berisiko.** Merge ke main, menambah akun, dan push paksa selalu menunggu pengguna.

## 5. Konsep inti

| Istilah | Arti |
| --- | --- |
| Workspace | Satu project: repo git, vault, roster agent, papan tugas |
| Agent | Satu panel terminal yang menjalankan opencode dengan profil sendiri |
| Profil | Folder data dan config terpisah per agent (berisi login opencode) |
| Role | Template: instruksi, skills, permission, tool MCP (Lead, Coder, Reviewer, Tester, Docs) |
| Fokus / owns | Deskripsi dan pola path yang menjadi tanggung jawab agent |
| Lead | Agent pengarah; satu per workspace |
| Supervisor | Komponen core yang memantau agent, membuat checkpoint, commit, dan push |
| Checkpoint | Catatan progres agent (fakta git, fakta sistem, ringkasan agent) |
| Handoff | Dokumen serah terima tugas di vault |
| Standby | Agent cadangan yang dapat mengambil alih |
| Tab Claude Web | Tab berisi claude.ai milik satu akun yang dipakai manusia; bukan agent dan tidak dikendalikan core (versi Full) |
| Paket handoff | Berkas `HANDOFF.md` yang disusun core dari fakta git dan sistem agar akun lain bisa melanjutkan tugas (versi Full) |
| Prompt pengambilalihan | Teks perintah dari templat yang ditempel pengguna ke akun pengganti agar membaca paket handoff dan melanjutkan (versi Full) |

## 6. Perbandingan versi

| Area | MVP | Full Production |
| --- | --- | --- |
| UI | TUI (ratatui) di Windows Terminal | GUI native Windows dengan terminal tertanam, dashboard, papan tugas |
| Jumlah agent | 2 sampai 5 | Tidak dibatasi keras, peringatan di atas ambang |
| Profil terpisah per akun | Ya | Ya, ditambah wizard login per agent |
| Lead sebagai pintu tunggal | Ya (dasar) | Ya, penuh dengan tool MCP lengkap |
| Deteksi limit | Pola teks layar dan error | API/server opencode bila tersedia, pola teks sebagai cadangan |
| Checkpoint dan handoff | Otomatis ke vault | Otomatis plus riwayat, diff, dan pemulihan satu klik |
| Commit dan snapshot | Commit di branch agent saat tugas selesai, snapshot `wip` berkala | Sama, ditambah push GitHub, penamaan commit, pencegahan secret |
| Vault Obsidian | Struktur dasar | Struktur penuh, indeks, ringkasan harian, repo git terpisah |
| Skills per role | Salin skills ke profil agent | Perpustakaan skills, versi, skills per project, sinkron live |
| Rotasi dan failover | Manual dengan saran dari Lead | Otomatis dengan kebijakan dan persetujuan |
| Promote Lead | Tidak | Ya |
| Keamanan secret | Folder ber-ACL, .gitignore otomatis | Windows Credential Manager, pemindaian secret, audit log |
| Distribusi | `cargo build`, zip portabel | Installer MSI/MSIX, penandatanganan kode, auto-update |
| Telemetri/log | Log berkas | Log terstruktur, ekspor diagnostik |
| Tab Claude Web dan handoff antar-akun | Tidak | Ya (H-01 sampai H-06), digerakkan manusia; lihat B2 dan C10 |

---

# Bagian A — PRD MVP

## A1. Sasaran MVP

Membuktikan bahwa: (1) beberapa opencode dengan login berbeda bisa berjalan berdampingan di satu aplikasi Windows; (2) satu Lead dapat memberi tugas ke worker; (3) saat worker limit, progres tersimpan dan dapat dilanjutkan.

**Kriteria sukses MVP**

- 3 agent berjalan stabil minimal 2 jam tanpa crash aplikasi.
- Tiap agent menggunakan login opencode berbeda dan tidak saling menimpa.
- Simulasi limit pada satu worker menghasilkan commit WIP, handoff di vault, dan tugas dapat dilanjutkan oleh worker lain tanpa kehilangan konteks.
- Pengguna dapat memerintah Lead untuk "lanjutkan project X" dan Lead membaca vault serta status git sebelum membagi tugas.

## A2. Cakupan MVP

**Termasuk**

1. Pembuatan workspace dari folder repo dan folder vault.
2. Roster dari berkas config TOML (agent, role, fokus, skills, model).
3. Menjalankan tiap agent di panel PTY (ConPTY) dengan env profil terpisah.
4. Grid panel di TUI: pindah fokus, perbesar satu panel, tampilan status.
5. Satu git worktree dan branch per agent.
6. MCP bridge sederhana untuk Lead: `roster_list`, `task_create`, `task_assign`, `task_list`, `task_complete` (nama usulan; hanya Lead yang menandai tugas selesai), `worker_status`, `worker_send`, `checkpoint_read`, `note_write`.
7. Deteksi status berbasis pola layar: idle, working, rate-limited, error.
8. Checkpoint otomatis (periodik, tugas selesai, limit) dan penulisan handoff ke vault.
9. Commit di branch agent saat Lead menandai tugas selesai. Pada tiap checkpoint berkala, snapshot disimpan ke `wip/<agent>/<task>` tanpa mengubah branch, index, atau berkas kerja agent.
10. Penyalinan skills dan instruksi role ke profil agent saat dijalankan.
11. Penyimpanan state di SQLite.

**Tidak termasuk di MVP**

- GUI native, push GitHub otomatis, rotasi otomatis penuh, promote Lead, auto-update, installer.

## A3. User story MVP

1. Sebagai pengguna, saya mendefinisikan 3 sampai 5 agent di config dan membuka workspace sehingga semua panel tampil dengan nama masing-masing.
2. Sebagai pengguna, saya login opencode di tiap panel sekali, dan sesinya tersimpan untuk sesi berikutnya.
3. Sebagai pengguna, saya memberi satu perintah ke Lead dan Lead membuat tugas serta menugaskannya ke worker yang cocok.
4. Sebagai pengguna, saya melihat status tiap agent (idle, working, limit, error) tanpa membuka tiap panel.
5. Sebagai pengguna, saat sebuah agent kena limit, saya mendapat notifikasi dan melihat bahwa progresnya sudah tersimpan.
6. Sebagai pengguna, saya dapat berkata "lanjutkan" keesokan harinya dan Lead memakai handoff untuk meneruskan pekerjaan.
7. Sebagai pengguna, saya dapat membuka catatan di vault Obsidian dan melihat ringkasan serta keputusan project.

## A4. Kebutuhan fungsional MVP

| ID | Kebutuhan |
| --- | --- |
| F-01 | Aplikasi membaca `cora.toml` dan memvalidasi roster (satu Lead, nama unik, path ada). |
| F-02 | Setiap agent dijalankan dengan direktori kerja = worktree-nya dan env `XDG_DATA_HOME`/`XDG_CONFIG_HOME` mengarah ke profilnya. |
| F-03 | Input keyboard diteruskan ke panel yang aktif; resize diteruskan ke PTY. |
| F-04 | Output tiap PTY diurai oleh parser layar untuk deteksi status. |
| F-05 | Supervisor membuat checkpoint saat tugas selesai, saat limit terdeteksi, dan tiap N menit. |
| F-06 | Checkpoint berisi branch, hash commit terakhir, ringkasan `git diff --stat`, tugas aktif, dan alasan. |
| F-07 | Saat limit terdeteksi, core melakukan commit WIP ke `wip/<agent>/<task>`, menulis handoff ke vault, dan memberi tahu Lead. |
| F-08 | Core meminta handoff tertulis dari agent bila agent masih responsif; bila tidak, memakai fakta git dan sistem saja. |
| F-09 | Hanya Lead yang menerima tool kontrol MCP. |
| F-10 | Lead dapat mengirim prompt ke worker lewat core; pesan dicatat di log. |
| F-11 | Core mengecek perubahan file worker terhadap pola `owns` dan menandai pelanggaran. |
| F-12 | `.env`, berkas auth, dan secret umum tidak pernah ikut commit. |
| F-13 | Skills dan instruksi role disalin ke profil agent saat start sesuai config. |
| F-14 | Semua state (agent, tugas, pesan, checkpoint) tersimpan di SQLite dan pulih saat aplikasi dibuka ulang. |

## A5. Kebutuhan non-fungsional MVP

- Windows 10 1809+ dan Windows 11, x86\_64.
- Penggunaan memori aplikasi di luar proses opencode di bawah 200 MB untuk 5 agent.
- Aplikasi tetap responsif saat 5 panel menghasilkan output bersamaan.
- Tidak ada kehilangan data jika aplikasi ditutup paksa; state terakhir dapat dipulihkan.
- Berkas auth dan data profil hanya dapat dibaca akun Windows pengguna.

## A6. Arsitektur MVP

Workspace Cargo:

- `cora-core`: model agent/tugas/checkpoint, supervisor, message bus (tanpa UI)
- `cora-pty`: pembungkus PTY (`portable-pty`, ConPTY) dan parser layar (`vt100` atau `alacritty_terminal`)
- `cora-mcp`: server MCP untuk Lead
- `cora-vault`: baca/tulis vault, template handoff
- `cora-git`: operasi worktree, commit, diff
- `cora-tui`: aplikasi ratatui

Komponen utama: `tokio` untuk async, `rusqlite` untuk state, `serde` dan `toml` untuk config, `crossterm` dan `ratatui` untuk UI. Core dipisah dari UI agar UI GUI di versi Full dapat memakai core yang sama.

## A7. Milestone MVP

| Milestone | Isi | Hasil |
| --- | --- | --- |
| M0 Spike | Verifikasi: ConPTY menjalankan opencode; variabel XDG memisahkan login di Windows; opencode native vs WSL; ada tidaknya server/API opencode untuk status | Keputusan teknis tertulis |
| M1 | Satu panel opencode dengan profil terpisah di TUI | Login terpisah terbukti |
| M2 | Grid beberapa panel, fokus, resize, simpan layout | Multi-panel stabil |
| M3 | Worktree otomatis, SQLite, roster dari config | Isolasi lengkap |
| M4 | MCP bridge untuk Lead, papan tugas, pesan | Lead dapat mengarahkan worker |
| M5 | Deteksi status, checkpoint, handoff, auto-commit lokal | Skenario limit lulus |
| M6 | Skills per role, stabilisasi, dokumentasi | MVP siap dipakai sendiri |

---

# Bagian B — PRD Full Production

## B1. Sasaran

Menjadikan CORA aplikasi harian yang andal, nyaman, aman, dan dapat dipasang oleh orang lain di Windows tanpa mengutak-atik config manual.

**Kriteria sukses**

- Instalasi dan pembuatan workspace pertama selesai dalam kurang dari 10 menit oleh pengguna baru.
- Kegagalan satu agent tidak pernah menghilangkan progres yang sudah dikerjakan.
- Sesi 8 jam dengan 6 agent berjalan tanpa crash.
- Pemulihan dari limit ke pekerjaan berlanjut otomatis atau dengan satu klik.

## B2. Fitur tambahan dibanding MVP

### Antarmuka

- GUI native Windows dengan panel terminal tertanam, tab, dan layout yang dapat disimpan.
- Dashboard: status tiap agent, tugas aktif, penggunaan, riwayat limit, grafik waktu kerja.
- Papan tugas visual (kanban) yang tersinkron dengan SQLite dan vault.
- Penampil diff dan review per branch agent.
- Kotak percakapan khusus Lead sebagai antarmuka utama, dengan panel worker sebagai tampilan pemantauan.
- Tema, ukuran font, dan pintasan keyboard.

### Manajemen akun dan roster

- Wizard menambah agent: nama, role, fokus, model, login opencode terpandu.
- Role template bawaan dan buatan sendiri.
- Tiap role punya instruksi, skills, permission, dan tool MCP.
- Peringatan saat jumlah agent melewati ambang koordinasi yang sehat.

### Lead dan koordinasi

- Tool MCP lengkap: `roster_list`, `agent_add`, `agent_set_focus`, `agent_promote`, `task_*`, `worker_*`, `checkpoint_*`, `vault_*`, `git_*`.
- Fitur **promote**: bila Lead limit, agent standby diangkat menjadi Lead sementara dengan membaca state dari SQLite dan vault.
- Rencana kerja Lead selalu ditampilkan ke pengguna untuk persetujuan pada tugas besar.

### Deteksi dan ketahanan

- Integrasi dengan server/API opencode bila tersedia untuk status, sesi, dan limit yang akurat; pola layar menjadi cadangan.
- Pemulihan otomatis proses agent yang crash, dengan pembatasan percobaan ulang.
- Penjadwalan: cek berkala apakah akun yang limit sudah pulih, lalu lanjutkan tugas dari handoff.
- Kebijakan failover yang dapat dikonfigurasi: otomatis, minta persetujuan, atau manual.

### Git dan GitHub

- Commit otomatis dengan pesan konsisten, mis. `feat(auth): login endpoint [T-014][backend]`.
- Push ke GitHub dengan SSH atau token dari Windows Credential Manager, tidak lewat LLM.
- Pembuatan pull request dari branch agent dan ringkasan PR oleh Lead.
- Merge ke `main` hanya atas persetujuan pengguna setelah Reviewer lulus.
- Pemindaian secret sebelum commit dan push.

### Vault Obsidian

- Struktur penuh: `projects/<nama>/{overview, prd, decisions, tasks, handoffs, daily}`, `agents/`, `skills/`, `_index.md`.
- Ringkasan harian otomatis dan log keputusan.
- Vault sebagai repo git terpisah (private) dengan cadangan otomatis.
- Aplikasi Obsidian tidak wajib berjalan; core menulis berkas markdown langsung.

### Skills

- Perpustakaan skills global dan per project di vault.
- Pencatatan versi atau hash skill di checkpoint agar lanjutan konsisten.
- Sinkron ke profil agent tanpa restart penuh bila memungkinkan.
- Peninjauan skill sebelum dipasang, dan peringatan pada skill yang meminta akses berisiko.

### Keamanan

- Kredensial GitHub dan token di Windows Credential Manager.
- ACL ketat pada folder profil agent dan berkas auth.
- Audit log tindakan Lead (tool apa, kapan, atas perintah siapa).
- Mode permission per role (mis. Reviewer hanya baca).
- Isolasi worktree dan penolakan operasi di luar folder workspace.

### Tab Claude Web dan handoff antar-akun

Tujuan: saat sebuah akun kena limit, pekerjaannya dapat dilanjutkan di akun lain (termasuk akun claude.ai) tanpa menjelaskan ulang. Semua langkah yang menyentuh akun web digerakkan manusia. Fitur ini bukan cara menghindari batas pemakaian dan tidak dipromosikan seperti itu (Constitution, Batasan Proyek).

- **H-01 Tab Claude Web.** Tab berisi tampilan web claude.ai dengan profil terpisah per akun (cookie dan login tidak tercampur). Pengguna login dan mengetik sendiri. Core tidak menyuntik script, tidak mengirim prompt, dan tidak membaca isi halaman.
- **H-02 Paket handoff.** Saat limit atau atas permintaan, core menyusun `HANDOFF.md` dari fakta git dan sistem (format C10) dan menyimpannya di vault dan repo. Lead dan LLM hanya boleh menambah ringkasan, bukan menggantikan fakta (Constitution I).
- **H-03 Prompt pengambilalihan.** Tombol "Salin prompt pengambilalihan" menyalin templat C10 berisi tujuan, repo, branch, dan aturan kerja. Pengguna sendiri yang menempelnya ke akun pengganti.
- **H-04 Branch per akun.** Akun pengganti bekerja di `work/<akun>-<tugas>`, tidak pernah di `main`. Menggabungkan ke `main` tetap menunggu persetujuan pengguna (Constitution IV).
- **H-05 Mode A, terima hasil (bawaan).** Akun pengganti mengeluarkan patch atau berkas lengkap. Pengguna menempelnya ke kotak "Terima hasil"; core memeriksa, memindai secret, menerapkan ke branch H-04, commit, dan push dengan kredensial lokal. Kredensial tidak melewati LLM (Constitution V).
- **H-06 Mode B, push mandiri (opsional, belum diizinkan).** Akun pengganti clone dan push sendiri dari sandbox-nya ke branch H-04. Ini menaruh kredensial GitHub di lingkungan LLM, bertentangan dengan Constitution V. Hanya boleh dibangun setelah pemilik proyek menyetujui pengecualian tertulis atau amandemen (C8 butir 6).
- **Penanda limit manual.** Tombol "Kena limit" pada tab mengubah statusnya menjadi terhambat dan memicu H-02. Core tidak mendeteksi limit akun web secara otomatis.

### Distribusi dan operasional

- Installer MSI atau MSIX, penandatanganan kode, dan auto-update.
- Log terstruktur dan paket diagnostik untuk laporan bug.
- Berkas config versi dan migrasi skema SQLite.
- Dokumentasi pengguna dan contoh role/skills.

## B3. User story tambahan

1. Sebagai pengguna, saya menambah akun baru lewat wizard tanpa mengedit file config.
2. Sebagai pengguna, saya melihat satu dashboard yang menunjukkan siapa mengerjakan apa dan siapa yang sedang limit.
3. Sebagai pengguna, saat Lead limit, agent standby mengambil alih dan saya diberi tahu.
4. Sebagai pengguna, saya meninjau diff dan menyetujui merge dari dalam aplikasi.
5. Sebagai pengguna, saya menukar fokus atau skills sebuah agent kapan saja dan perubahan itu tercatat di vault.
6. Sebagai pengguna, saya mengekspor paket diagnostik saat ada masalah.
7. Sebagai pengguna, saya membuka project lama dan Lead merangkum kondisi terakhir serta langkah berikutnya sebelum bekerja.
8. Sebagai pengguna, saat sebuah akun kena limit, saya menyalin satu prompt dari CORA, menempelkannya ke akun lain (misalnya claude.ai), dan akun itu melanjutkan tugas dari progres yang sudah tersimpan.

## B4. Arsitektur Full

- Core yang sama dengan MVP, dengan tambahan modul: `scheduler`, `failover`, `audit`, `secrets`, `updater`.
- UI: GUI native berbasis Rust (kandidat `egui` atau `iced` dengan `alacritty_terminal` untuk rendering terminal). Keputusan akhir diambil setelah prototipe pada fase awal Full; alternatif cadangan adalah Tauri dengan xterm.js bila rendering terminal native terlalu mahal.
- Komunikasi UI dan core lewat channel internal; MCP bridge berjalan sebagai server lokal yang hanya menerima koneksi dari proses Lead.
- Penyimpanan: SQLite dengan migrasi, vault markdown, dan folder profil per agent.

## B5. Kebutuhan non-fungsional Full

- Stabil 8 jam dengan 6 agent aktif.
- Waktu start aplikasi di bawah 3 detik di laptop kelas menengah.
- Pemulihan dari penutupan paksa tanpa kehilangan state lebih dari beberapa detik terakhir.
- Semua operasi destruktif (hapus worktree, force push) meminta konfirmasi.
- Aksesibilitas dasar: kontras, ukuran font, navigasi keyboard.

## B6. Roadmap Full

| Fase | Isi |
| --- | --- |
| F1 | Refaktor core dari MVP, migrasi skema, log terstruktur |
| F2 | Prototipe GUI native dan keputusan UI final |
| F3 | Dashboard, papan tugas, penampil diff |
| F4 | Integrasi server/API opencode untuk status dan limit |
| F5 | Failover, scheduler pemulihan, promote Lead |
| F6 | Push GitHub, PR, pemindaian secret, Credential Manager |
| F7 | Perpustakaan skills lengkap, versi, skills per project |
| F8 | Installer, penandatanganan, auto-update, dokumentasi |
| F9 | Beta tertutup, perbaikan, rilis 1.0 |
| F10 | Tab Claude Web dan handoff antar-akun (H-01 sampai H-05); H-06 menunggu keputusan C8 butir 6. Bergantung pada F6 (pemindaian secret, kredensial) dan spike verifikasi sandbox akun web. Urutan terhadap F9 ditetapkan pemilik proyek |

---

# Bagian C — Spesifikasi bersama

## C1. Alur checkpoint dan limit

1. Supervisor mendeteksi limit atau error API pada agent X.
2. Status X menjadi `RateLimited`; supervisor mencatat waktu deteksi.
3. Core menyimpan snapshot semua perubahan di worktree X, kecuali berkas rahasia, ke `wip/X/<task>` tanpa mengubah branch, index, atau berkas kerja X (dan push pada versi Full).
4. Core membuat checkpoint dari fakta git dan sistem; bila X masih responsif, core meminta ringkasan handoff singkat.
5. Handoff ditulis ke `vault/projects/<nama>/handoffs/`.
6. Lead diberi tahu dan menyarankan penerima. Pengguna memutuskan: menyetujui saran, memilih sendiri kapan saja, atau menunggu pemulihan. Penerima adalah worker tanpa tugas aktif yang rolenya boleh mengedit, dan tugas dilanjutkan dari snapshot WIP.
7. Saat X pulih, tugas dilanjutkan dari handoff.

## C2. Format handoff

```
---
task: T-014
agent: backend
branch: wip/backend/T-014
last_commit: a1b2c3d
reason: rate_limited
---
## Selesai
## Belum
## Langkah berikut
## Catatan dan keputusan
```

## C3. Skema SQLite (ringkas)

| Tabel | Kolom utama |
| --- | --- |
| `workspace` | id, nama, repo\_path, vault\_path, dibuat |
| `agent` | id, workspace\_id, nama, role, fokus, owns\_json, skills\_json, model, profil\_dir, worktree, standby, prioritas |
| `task` | id, workspace\_id, judul, deskripsi, status, assignee\_id, depends\_on\_json, dibuat, diperbarui |
| `message` | id, dari, ke, isi, waktu |
| `checkpoint` | id, agent\_id, task\_id, branch, last\_commit, alasan, handoff\_path, waktu |
| `limit_state` | agent\_id, terdeteksi, retry\_after |
| `audit` | id, aktor, aksi, argumen\_json, waktu |

## C4. Tool MCP untuk Lead

| Tool | Fungsi | MVP | Full |
| --- | --- | --- | --- |
| `roster_list` | Daftar agent, role, status | Ya | Ya |
| `task_create` / `task_assign` / `task_list` | Kelola tugas | Ya | Ya |
| `task_complete` | Tandai tugas selesai setelah memeriksa hasil worker (nama usulan) | Ya | Ya |
| `worker_status` | Status ringkas worker | Ya | Ya |
| `worker_send` | Kirim prompt ke worker | Ya | Ya |
| `checkpoint_read` | Baca checkpoint dan handoff | Ya | Ya |
| `note_write` | Tulis catatan ke vault | Ya | Ya |
| `agent_add` / `agent_set_focus` | Ubah roster (butuh persetujuan) | Tidak | Ya |
| `agent_promote` | Angkat agent standby jadi Lead | Tidak | Ya |
| `git_status` / `git_merge_request` | Status git dan permintaan merge | Tidak | Ya |

## C5. Role bawaan

| Role | Tugas | Permission umum |
| --- | --- | --- |
| Lead | Perencanaan, vault, koordinasi, ringkasan | Tidak menulis kode; punya tool kontrol |
| Coder | Implementasi di area `owns` | Edit di worktree sendiri |
| Reviewer | Review diff, cek konsistensi dengan keputusan | Baca saja |
| Tester | Menulis dan menjalankan tes, reproduksi bug | Edit di `tests/**` |
| Docs | Dokumentasi | Edit di `docs/**` |

## C6. Struktur config contoh

```toml
[workspace]
name = "nama-app"
repo = "D:/projects/nama-app"
vault = "D:/vault"

[[agent]]
name = "lead"
role = "lead"
skills = ["task-planning", "obsidian-notes", "git-workflow"]

[[agent]]
name = "backend"
role = "coder"
focus = "API dan database"
owns = ["src/api/**", "src/db/**"]
skills = ["rust-backend", "api-design", "handoff-writing"]
```

## C7. Risiko dan mitigasi

| Risiko | Dampak | Mitigasi |
| --- | --- | --- |
| Variabel XDG tidak memisahkan login di Windows seperti yang diharapkan | Inti konsep gagal | Spike M0; cadangan: ubah `USERPROFILE`/`HOME` per proses atau jalankan di WSL |
| Pola teks limit berubah antar versi opencode | Deteksi gagal | Pakai API/server opencode di Full; pola layar dapat diperbarui lewat config |
| ConPTY dan parser layar menghasilkan bug render atau input | UX buruk | Uji awal di M1 dan M2; pakai library matang |
| Agent menimpa pekerjaan agent lain | Konflik | Worktree per agent, `owns`, review sebelum merge |
| Agent yang limit tidak bisa menulis handoff | Konteks hilang | Checkpoint dari fakta git dan sistem sebagai sumber utama |
| Token atau secret bocor ke repo | Keamanan | Pemindaian secret, .gitignore otomatis, Credential Manager |
| Skills luar memuat instruksi berbahaya | Keamanan | Tinjau sebelum pasang, permission per role |
| Terlalu banyak skills memperberat konteks | Kualitas turun | Batas 3 sampai 6 skill per agent |
| Pemakaian banyak akun melanggar ketentuan penyedia | Akun diblokir | Gunakan akun yang sah dimiliki dan diizinkan; baca ketentuan opencode dan penyedia model; jangan dipromosikan sebagai cara menghindari batas |
| Tab Claude Web diperlakukan sebagai otomasi akun web | Akun diblokir; melanggar ketentuan pemakaian | Tab hanya menampilkan web; tanpa injeksi script, tanpa kirim atau baca otomatis; manusia yang menempel prompt dan hasil |
| Akun pengganti push sendiri dengan token di sandbox (Mode B) | Kredensial berada di lingkungan LLM; bertentangan dengan Constitution V | Mode A sebagai bawaan; Mode B hanya dengan pengecualian tertulis, token fine-grained terbatas ke satu repo dan berumur pendek, hanya ke branch `work/*` |
| Sandbox akun pengganti direset atau limit datang di tengah kerja | Pekerjaan hilang | Prompt mewajibkan commit dan push WIP sering; paket handoff selalu bisa disusun ulang dari repo |
| Dua akun mengerjakan berkas yang sama | Konflik | Branch per akun, penanda pemilik tugas di vault, merge hanya atas persetujuan pengguna |
| WebView tertanam menambah pemakaian memori di luar proses opencode | Batas 200 MB terlampaui | Ukur di spike; tetapkan apakah proses WebView dihitung (C8 butir 7) |
| Biaya Full terlalu besar | Proyek berhenti | MVP sebagai gerbang: lanjut ke Full hanya jika kriteria sukses MVP tercapai |

## C8. Pertanyaan terbuka

1. opencode dijalankan native di Windows atau lewat WSL? (diputuskan di M0)
2. Apakah opencode menyediakan server/API/event yang dapat dipakai untuk status dan limit? (diputuskan di M0)
3. UI Full: `egui`, `iced`, atau Tauri? (diputuskan di F2)
4. Apakah proyek ini hanya untuk dipakai sendiri atau akan dirilis ke orang lain? (menentukan kebutuhan installer, lisensi, dan dukungan)
5. Model apa saja yang dipakai Lead dan worker, dan bagaimana kebijakan fallback-nya?
6. Apakah Mode B (H-06, akun web push sendiri) diizinkan lewat pengecualian atau amandemen Constitution V? Tanpa keputusan ini hanya Mode A yang dibangun.
7. Apakah memori proses WebView tertanam dihitung dalam batas 200 MB di luar proses opencode?
8. Apakah sandbox akun claude.ai yang dipakai (gratis atau berbayar) benar-benar dapat clone, membaca, dan push ke repo dengan akses jaringan yang tersedia? Diverifikasi lewat spike sebelum F10 (Constitution VII).

## C9. Keputusan yang sudah diambil

- Aplikasi native dengan Rust.
- Target Windows saja untuk tahap ini.
- Satu Lead sebagai pintu interaksi tunggal, dengan memori di vault Obsidian.
- Core Rust yang menangani deteksi limit, checkpoint, commit, dan push.
- Roster dinamis; tiap agent punya role, fokus, dan skills sendiri.
- Dua versi pengembangan: MVP, lalu Full Production.
- Handoff antar-akun ke claude.ai berjalan manual: pengguna menempel prompt pengambilalihan ke akun pengganti dan akun itu melanjutkan serta push ke repo GitHub yang sama. CORA tidak mengirim atau membaca halaman web akun secara otomatis (keputusan pemilik proyek, 2026-12-06).
- Fitur ini masuk versi Full (B2, F10), bukan MVP, sesuai Constitution VII.

## C10. Paket handoff dan prompt pengambilalihan (versi Full)

### Isi `HANDOFF.md`

Disusun core dari fakta git dan sistem; ringkasan LLM bersifat tambahan (Constitution I). Tidak memuat secret (Constitution V).

```
---
task: T-014
agent: backend
from_account: akun-1
branch_asal: wip/backend/T-014
branch_kerja: work/akun-2-T-014
base_commit: a1b2c3d
repo: <url repo>
reason: rate_limited
created: <waktu>
---
## Tujuan
## Selesai
## Belum
## Langkah berikut
## File relevan
## Ringkasan peta kode
## Aturan kerja
## Catatan dan keputusan
```

- `File relevan` hanya memuat berkas yang terkait tugas, dengan ukuran total dibatasi agar muat di konteks akun gratis. Batasnya ditetapkan di spesifikasi.
- `Ringkasan peta kode` diambil dari bagian graph yang relevan, bukan seluruh graph.

### Templat prompt pengambilalihan

```
Kamu melanjutkan pekerjaan akun lain pada repo {repo}.
1. Baca HANDOFF.md di branch {branch_kerja} (atau bagian yang ditempel di bawah).
2. Pahami Tujuan, Selesai, Belum, dan Langkah berikut. Jangan mengulang yang sudah selesai.
3. Kerjakan hanya tugas {task}. Jangan ubah berkas di luar wilayah tugas.
4. Bekerja di branch {branch_kerja}. Jangan menyentuh main.
5. Commit dan simpan hasil sering, termasuk pekerjaan setengah jadi, karena sesi bisa terputus.
6. Jangan menampilkan token, kunci, atau isi .env.
7. Di akhir, perbarui HANDOFF.md: Selesai, Belum, Langkah berikut.
Format hasil: {format_mode_a} atau {format_mode_b}
```

### Dua mode penyimpanan hasil

| | Mode A (bawaan) | Mode B (opsional, belum diizinkan) |
| --- | --- | --- |
| Siapa yang push | Core CORA dengan kredensial lokal | Akun pengganti dari sandbox-nya |
| Kredensial lewat LLM | Tidak | Ya |
| Sesuai Constitution V | Ya | Tidak, perlu pengecualian atau amandemen |
| Langkah pengguna | Tempel prompt, lalu tempel hasil ke "Terima hasil" | Tempel prompt dan login GitHub di sandbox |
