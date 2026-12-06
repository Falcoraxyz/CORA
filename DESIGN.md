# DESIGN CORA — Antarmuka dan Rancangan Teknis

Draf 0.1 · 26 November 2026 · Turunan dari PRD CORA Draf 0.1 · Acuan gaya: Orca 1.4.277

## 0. Sumber dan batasnya

| Tanda | Arti |
| --- | --- |
| **[REA]** | Hasil analisis statis REA atas paket Linux Orca 1.4.277. Cakupannya parsial: 5 berkas JavaScript diparse (3 lengkap) dari sekitar 6.159 sumber |
| **[SRC]** | Dibaca dari source atau style guide Orca tag `v1.4.277`, atau diparse langsung dari paket rilis |
| (tanpa tanda) | Keputusan desain CORA. Ini usulan, belum diuji |

- Sebagian besar fakta Orca di sini **[SRC]**. REA melaporkan nol API bridge padahal berkas preload jelas membukanya, jadi angka nol REA tidak dipakai.
- Orca tidak pernah dijalankan. Kemiripan visual disusun dari token, ukuran, dan aturan gaya, belum dibandingkan dengan tampilan aslinya.
- Yang dipinjam adalah **pola** tata letak dan interaksi. CORA memakai nama, warna, dan aset sendiri; logo, maskot, dan ikon Orca tidak dipakai. Orca berlisensi MIT; bila kelak ada kode yang disalin, sertakan pemberitahuan lisensinya.

## 1. Prinsip UI

1. **Tenang dan monokrom.** Chrome memakai abu netral; warna hanya untuk status, fokus, dan tindakan berbahaya. [SRC: `docs/STYLEGUIDE.md`]
2. **Terminal adalah isi utama.** UI CORA membingkai opencode, tidak bersaing dengannya. [SRC]
3. **UI tidak boleh mengklaim lebih.** "Tersimpan" hanya tampil setelah core punya hash commit. "Ter-push" hanya setelah remote menerima. Selama proses, pakai kata proses: "Menyimpan…". [SRC] Ini menjaga PRD §4.1.
4. **Satu pintu.** Panel Lead selalu paling menonjol; panel worker untuk memantau dan bisa diambil alih (PRD §4.2).
5. **Status tidak hanya warna.** Selalu ada bentuk ikon dan label teks.
6. **Tidak tahu itu status.** Bila deteksi tidak yakin, tampilkan "Tak terverifikasi", bukan "Idle". [SRC: Orca membedakan status tanpa bukti]
7. **Keputusan berisiko menunggu manusia** di permukaan persetujuan yang tidak bisa diubah tema atau skill (PRD §4.5). [SRC: pola dialog `security`]

## 2. Pemetaan Orca → CORA

| Pola di Orca | Padanan CORA | Versi |
| --- | --- | --- |
| Satu shell dengan view aktif (`terminal`, `tasks`, `settings`, dll.) [SRC] | View: `workspace`, `tasks`, `activity`, `diff`, `settings` | Full |
| App rail 40 px [SRC] | Rail: Workspace, Tugas, Aktivitas, Review, Pengaturan | Full |
| Sidebar daftar workspace [SRC] | **Roster agent** | MVP, Full |
| Tab dan split pane berisi terminal [SRC] | Grid panel agent (satu PTY per agent) | MVP, Full |
| Sidebar kanan bertab (explorer, source control, checks, dll.) [SRC] | Tab: Tugas, Checkpoint, Git, Vault, Pesan | Full |
| Status bar [SRC] | Ringkasan: agent aktif, limit, commit terakhir | MVP, Full |
| Jendela popout dashboard [SRC] | Popout dashboard (opsional, setelah F3) | Full |
| Settings dengan sidebar berkelompok [SRC] | Grup: Workspace, Agent, Git, Vault, Tampilan, Keamanan | Full |
| Satu objek bridge `window.api` per domain [SRC] | Channel `Command`/`Event` bertipe antara UI dan core | MVP, Full |

## 3. Arsitektur informasi

```mermaid
flowchart LR
  App --> WS[Workspace]
  App --> T[Tugas]
  App --> A[Aktivitas]
  App --> R[Review]
  App --> S[Pengaturan]
  WS --> Roster
  WS --> Panel[Panel agent]
  WS --> Side[Sidebar kanan]
  T --> Kanban
  A --> Dash[Status, limit, waktu kerja]
  R --> Diff[Diff per branch dan persetujuan merge]
```

MVP hanya punya view Workspace; daftar tugas dan checkpoint muncul sebagai overlay.

## 4. GUI Full

### 4.1 Tata letak

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ Title bar 36: nama-app · repo          [2 jalan · 1 limit]      ─  □  ✕  │
├──┬─────────────┬──────────────────────────────────────┬──────────────────┤
│  │ ROSTER      │ lead ◐ │ backend ⊘ │ tester ○      + │ Tugas Ckpt Git … │
│R │ ◐ lead      ├──────────────────────┬───────────────┤                  │
│a │ ⊘ backend   │                      │ backend       │ T-014 dialihkan  │
│i │ ○ tester    │ Panel Lead           ├───────────────┤ T-015 antre      │
│l │             │                      │ tester        │                  │
│  │ + Agent     ├──────────────────────┤               │                  │
│40│ 280         │ Perintah ke Lead…    │               │ 350              │
├──┴─────────────┴──────────────────────┴───────────────┴──────────────────┤
│ Status bar 24: checkpoint terakhir 18:42 · a1b2c3d · belum di-push       │
└──────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Ukuran

| Elemen | Default | Minimum / maksimum | Asal |
| --- | --- | --- | --- |
| Title bar | 36 px | tetap | [SRC] |
| App rail | 40 px | tetap | [SRC] |
| Sidebar kiri | 280 px | 220 / 500 | [SRC] |
| Sidebar kanan | 350 px | 220 / 50% jendela | default dan minimum [SRC]; maksimum CORA |
| Baris tab | 32 px | tetap | [SRC] |
| Status bar | 24 px | tetap | [SRC] |
| Area klik pembagi panel | 7 px di tiap sisi garis | sorot setelah 200 ms | [SRC] |
| Panel terminal | — | 640 px (±80 kolom pada font 13 px) | CORA |
| Jendela | 1440 × 900 | 1024 × 640 | CORA |

Aturan responsif:

- Rail + kiri + kanan memakan 670 px. Bila area tengah menjadi kurang dari 640 px, sidebar kanan menutup otomatis (jendela di bawah 1310 px).
- Dua panel 80 kolom berdampingan butuh area tengah minimal 1280 px. Pada 1920 px hal itu tercapai bila sidebar kanan ditutup.
- Bila panel tidak muat, panel menjadi tab. PTY yang tersembunyi mempertahankan ukuran terakhir.

### 4.3 Kartu agent (roster)

```text
◐ backend                    Coder
  API dan database
  T-014 · Bekerja · 12 mnt
  wip/backend/T-014 · a1b2c3d ✓
```

| Baris | Isi | Aturan |
| --- | --- | --- |
| 1 | Ikon status, nama, role | Lead selalu di urutan teratas |
| 2 | Fokus | Dipotong satu baris; lengkap di tooltip |
| 3 | Tugas, status, durasi | Saat limit: "Limit · coba lagi 21:00" hanya bila `retry_after` diketahui |
| 4 | Branch, commit terakhir | `✓` hanya bila checkpoint tersimpan |

Penanda tambahan: `standby` (badge), pelanggaran `owns` (ikon peringatan + daftar path, F-11).

### 4.4 Panel agent

- Header: ikon status, nama, tugas, tombol **Perbesar**, **Checkpoint sekarang**, menu.
- Panel Lead punya kotak perintah di bawahnya. Teks dikirim ke PTY Lead lewat core; terminalnya tetap bisa diketik langsung.
- Panel worker di versi Full default **Pantau** (input terkunci). Tombol **Ambil alih** membuka input dan memasang pita "Diambil alih"; core menunda `worker_send` selama itu.
- Fokus panel ditandai garis `ring` 2 px. Tidak ada bayangan.

### 4.5 Sidebar kanan

| Tab | Isi | Tindakan |
| --- | --- | --- |
| Tugas | Daftar per status, dependensi | Buka, tugaskan ulang |
| Checkpoint | Riwayat, alasan, handoff | Buka handoff, pulihkan |
| Git | Branch per agent, `diff --stat` | Buka Review |
| Vault | Catatan project | Buka di Obsidian |
| Pesan | Log `worker_send` dan audit | Saring per agent |

### 4.6 View lain

| View | Isi utama | Fase PRD |
| --- | --- | --- |
| Tugas | Kanban: Antre, Ditugaskan, Dikerjakan, Terhambat, Review, Selesai. MVP hanya empat status: Antre, Dikerjakan, Terhambat, Selesai | F3 |
| Aktivitas | Status tiap agent, riwayat limit, grafik waktu kerja. Angka penggunaan hanya bila sumbernya tersedia | F3, F4 |
| Review | Diff per branch, hasil Reviewer, tombol Setujui merge | F3, F6 |
| Wizard agent | Nama → role → fokus/owns → model → skills → login → ringkasan | belum ada di roadmap B6 |
| Pengaturan | Grup di §2 | bertahap |

## 5. TUI MVP (ratatui)

```text
 CORA · nama-app                       2 jalan · 1 limit
┌ AGENT ─────────┬ lead ◐ Bekerja ──────────┬ backend ⊘ Limit ─────────┐
│▶ ◐ lead        │                          │ rate limit terdeteksi    │
│  ⊘ backend     │  (terminal opencode)     │                          │
│  ○ tester      │                          ├ tester ○ Idle ───────────┤
│                │                          │                          │
│                │                          │  (terminal opencode)     │
└────────────────┴──────────────────────────┴──────────────────────────┘
 ✓ backend tersimpan a1b2c3d · handoff T-014 ditulis
 Ctrl+G lalu: 1-5 fokus  z perbesar  t tugas  c ckpt  q keluar
```

| Hal | Rancangan |
| --- | --- |
| Input | Semua tombol diteruskan ke panel fokus (F-03), kecuali tombol awalan |
| Tombol awalan | Usulan `Ctrl+G`, bisa diubah di config. Uji bentrok dengan opencode dan Windows Terminal di M1. Tekan dua kali untuk meneruskannya ke panel |
| Perintah | `1`–`5` fokus, `←↑↓→` pindah, `z` perbesar, `t` tugas, `c` checkpoint, `n` notifikasi, `q` keluar dengan konfirmasi |
| Layout | Lead di kiri, maksimal 2 worker terlihat, sisanya lewat roster |
| Lebar sempit | Di bawah 100 kolom: roster menjadi satu baris atas dan satu panel penuh |
| Resize | Ukuran panel diteruskan ke PTY (F-03) |
| Notifikasi | Baris di atas bantuan; tetap ada sampai dibaca untuk limit dan error |
| Warna | Truecolor sesuai token; tanpa truecolor pakai 16 warna terminal. Ikon dan label tetap |

## 6. Status agent

| Status | GUI | TUI | Token | Pemicu | Versi |
| --- | --- | --- | --- | --- | --- |
| Memulai | cincin berputar abu | `…` | `idle` | PTY dibuat | MVP |
| Idle | titik kosong | `○` | `idle` | Prompt siap | MVP |
| Bekerja | cincin berputar | `◐` | `working` | Pola atau API | MVP |
| Menunggu Anda | tanda tanya | `?` | `waiting` | Minta izin atau jawaban | Full |
| Limit | lingkaran tercoret | `⊘` | `limit` | Pola limit atau API | MVP |
| Error | silang | `✕` | `error` | Error API, proses keluar | MVP |
| Tak terverifikasi | cincin putus-putus | `◌` | `muted` | Tidak ada sinyal yang bisa dipercaya | MVP |
| Berhenti | garis | `–` | `muted` | Dihentikan pengguna | MVP |

PRD meminta idle, working, rate-limited, dan error; empat lainnya tambahan. "Tugas selesai" adalah status **tugas**, bukan status agent.

Dengan `prefers-reduced-motion` atau pengaturan hemat gerak, cincin berhenti berputar tetapi tetap berbeda bentuk.

```mermaid
stateDiagram-v2
  [*] --> Memulai
  Memulai --> Idle
  Memulai --> Error
  Idle --> Bekerja
  Bekerja --> Idle
  Bekerja --> Menunggu
  Menunggu --> Bekerja
  Bekerja --> Limit
  Bekerja --> Error
  Limit --> Idle: pulih
  Error --> Memulai: coba ulang
  Bekerja --> TakTerverifikasi: sinyal hilang
  TakTerverifikasi --> Bekerja
  TakTerverifikasi --> Idle
  Idle --> Berhenti
```

Dari status apa pun, pengguna dapat menghentikan agent dan proses dapat keluar.

## 7. Alur limit dan checkpoint

```mermaid
sequenceDiagram
  participant X as Agent X
  participant C as Core (supervisor)
  participant G as Git
  participant V as Vault
  participant L as Lead
  participant U as Pengguna
  X->>C: output cocok pola limit
  C->>C: status Limit, catat waktu
  C->>G: snapshot ke wip/X/task (tanpa secret)
  G-->>C: hash commit
  C->>C: simpan checkpoint dari fakta git dan sistem
  C->>V: tulis handoff
  C-->>U: "Progres tersimpan" + hash
  C->>L: beri tahu, minta pilihan
  L->>C: alihkan atau tunggu
```

### 7.1 Teks UI per langkah

| Keadaan | Teks | Tindakan |
| --- | --- | --- |
| Limit terdeteksi | "backend kena limit. Menyimpan progres…" | — |
| Commit berhasil | "Tersimpan a1b2c3d. Menulis handoff…" | Lihat diff |
| Selesai | "Handoff T-014 siap." | **Alihkan**, Tunggu |
| Handoff dari agent tidak ada | "Handoff disusun dari data git dan sistem." | Buka |
| Commit gagal | "Progres BELUM tersimpan: <alasan>." | Coba lagi, Buka folder |
| Secret terdeteksi | "1 berkas tidak disertakan karena diduga secret." | Lihat daftar |
| Vault gagal ditulis | "Commit tersimpan, handoff gagal ditulis." | Coba lagi |
| Push gagal (Full) | "Tersimpan lokal, belum di-push." | Coba lagi |

Checkpoint di SQLite adalah satu-satunya sumber untuk teks "tersimpan".

### 7.2 Snapshot tanpa memindahkan branch

PRD meminta satu branch per agent **dan** commit WIP ke `wip/<agent>/<task>`. Usulan: core menulis commit WIP dengan index sementara, sehingga branch, index, dan berkas kerja agent tidak berubah.

```text
GIT_INDEX_FILE=<sementara>
  git read-tree HEAD
  git add -A -- . ':(exclude,glob)**/.env*' ':(exclude,glob)**/auth.json'
  tree   = git write-tree
  parent = ujung wip bila ada, selain itu HEAD
           (tambahkan HEAD sebagai parent kedua bila belum menjadi leluhur ujung wip)
  commit = git commit-tree tree -p parent...
  git update-ref refs/heads/wip/<agent>/<task> commit
```

- Letakkan index sementara di folder data CORA, di luar worktree. Di worktree tertaut, `.git` adalah berkas, bukan folder, sehingga path `.git/<nama>` gagal.
- Periksa hasil setiap langkah dan berhenti pada kegagalan pertama.
- Daftar pengecualian di atas hanya contoh minimum. Core juga memindai isi berkas sebelum `write-tree` (F-12).
- Berkas rahasia yang **sudah** terlacak tetap berisi versi `HEAD`; perubahannya tidak ikut. Tampilkan peringatan.
- `<agent>` dan `<task>` divalidasi sebagai nama ref yang sah.
- Penerima tugas membuat checkpoint pekerjaannya sendiri dulu, lalu memulai branch baru dari ujung `wip`.
- Simulasi kegagalan: tutup paksa di tiap langkah. Ref hanya berubah di langkah terakhir.

### 7.3 Format handoff

Format PRD C2 dipakai apa adanya. Tambahan yang diusulkan di frontmatter: `source: agent | system` dan `created_at`. Versi Full menambah `skills_hash`.

## 8. Token visual

Dark adalah default. Nilai milik CORA.

| Token | Dark | Light | Pakai |
| --- | --- | --- | --- |
| `background` | `#0F1113` | `#FFFFFF` | Kanvas, terminal |
| `panel` | `#171A1D` | `#F6F7F8` | Sidebar, kartu |
| `accent` | `#23282D` | `#E9ECEF` | Hover, baris aktif |
| `border` | `#2C3237` | `#D8DDE1` | Garis tipis dekoratif |
| `divider` | `#68737D` | `#7A848D` | Pembagi panel |
| `foreground` | `#ECEEF0` | `#14171A` | Teks |
| `muted` | `#9AA4AD` | `#55606A` | Teks sekunder |
| `ring` | `#5BB8AA` | `#0F766E` | Fokus |
| `idle` | `#87929C` | `#66717B` | Idle, memulai |
| `working` | `#E3B341` | `#855D00` | Bekerja |
| `waiting` | `#F0883E` | `#A84600` | Menunggu |
| `limit` | `#BE95FF` | `#7C3FC4` | Limit |
| `success` | `#3FB950` | `#18702F` | Tersimpan, lulus |
| `error` | `#FF6B63` | `#C4232B` | Error, destruktif |

| Aspek | Aturan |
| --- | --- |
| Font UI | Geist bila dibundel (sertakan lisensinya), cadangan Segoe UI [SRC: Orca memakai Geist] |
| Font mono | Cascadia Code, cadangan Consolas |
| Skala | 14 isi, 13 baris padat, 12 path, 11 label kategori kapital [SRC] |
| Radius | 6 px tombol dan input, 10 px kartu, penuh untuk badge |
| Elevasi | Tiga saja: garis, bayangan halus, melayang [SRC] |
| Ikon | Lucide, 16 px, warna mengikuti teks [SRC] |
| Tombol | Satu tombol utama per alur; Batal tidak berwarna [SRC] |
| Umpan balik | <100 ms tanpa; sampai 1 s nonaktif; 1–3 s spinner; >3 s sebut tahapnya [SRC] |

## 9. Rancangan teknis

### 9.1 Modul

```mermaid
flowchart TD
  TUI[cora-tui] -->|Command| CORE[cora-core]
  GUI[GUI Full] -->|Command| CORE
  CORE -->|Event| TUI
  CORE -->|Event| GUI
  CORE --> PTY[cora-pty]
  CORE --> GIT[cora-git]
  CORE --> VAULT[cora-vault]
  CORE --> DB[(SQLite)]
  MCP[cora-mcp] --> CORE
  PTY --> OC[proses opencode per agent]
  OC -.hanya Lead.-> MCP
```

Crate mengikuti PRD A6. Akses SQLite tetap di `cora-core` pada MVP.

### 9.2 Bridge UI–core

UI tidak menyentuh PTY, git, vault, atau kredensial secara langsung. Orca memisahkan UI lewat satu bridge per domain, tetapi bridge-nya besar (sekitar 999 channel `invoke` literal [SRC]). CORA menjaga bridge kecil dan bertipe.

```rust
enum Command {
    Agent(AgentCmd),        // Start, Stop, Input, Resize, TakeOver
    Task(TaskCmd),          // Create, Assign, List
    Checkpoint(CkptCmd),    // Create, Read
    Approval(ApprovalCmd),  // Approve, Reject (Full)
}

enum Event {
    TerminalOutput { agent: AgentId, bytes: Vec<u8> },
    StatusChanged { agent: AgentId, status: Status },
    CheckpointChanged { id: CheckpointId, state: SaveState },
    TaskChanged(TaskId),
    ApprovalRequested(ApprovalId),
}
// SaveState: Saving | Committed(hash) | HandoffWritten | Pushed | Failed(reason)
```

- Output terminal memakai antrean terbatas per agent dan digabung per frame agar 5–6 panel tetap responsif.
- Pembacaan PTY, git, dan vault tidak berjalan di thread UI.

### 9.3 MCP untuk Lead (F-09)

| Hal | Rancangan |
| --- | --- |
| Tool MVP | `roster_list`, `task_create`, `task_assign`, `task_list`, `worker_status`, `worker_send`, `checkpoint_read`, `note_write` |
| Akses | Konfigurasi MCP hanya ditulis ke profil Lead; token acak per sesi; transport lokal saja |
| Fakta git untuk Lead | `worker_status` dan `checkpoint_read` menyertakan branch, commit terakhir, dan `diff --stat` |
| Batas | Proses lain milik pengguna Windows yang sama mungkin bisa membaca token; ini bukan batas keamanan penuh |
| Audit | Setiap panggilan dicatat (MVP di log, Full di tabel `audit`) |

### 9.4 Data

Skema PRD C3 dipakai. Usulan tambahan:

| Tabel | Tambahan | Alasan |
| --- | --- | --- |
| `agent` | `status`, `status_since` | Pemulihan tampilan (F-14); setelah restart dimuat sebagai Tak terverifikasi |
| `checkpoint` | `wip_commit`, `save_state` | Membedakan commit agent dari snapshot |
| `task` | nilai status MVP: `todo`, `in_progress`, `blocked`, `done` (spec FR-029); `assigned` dan `review` hanya Full | Belum didefinisikan PRD |
| `approval` (baru, Full) | aksi, argumen, status, waktu | Persetujuan bertahan saat restart |

### 9.5 Isolasi dan keamanan

- Tiap agent: worktree sendiri, `XDG_DATA_HOME` dan `XDG_CONFIG_HOME` sendiri (F-02). **Pemisahan login lewat XDG di Windows belum terbukti** dan menjadi gerbang M0.
- Folder profil ber-ACL untuk pengguna Windows saja. `owns` (F-11) mendeteksi, tidak mencegah.
- Permukaan persetujuan: merge ke `main`, tambah akun, ubah roster, force push, hapus worktree. Tampilkan aksi, target, peminta, dan akibat. Fokus awal pada **Tolak**.
- Akun yang dipakai harus sah dimiliki dan diizinkan penyedia (PRD C7). UI menyajikan failover sebagai pemulihan pekerjaan, bukan cara menghindari batas.

### 9.6 Keputusan UI Full (F2)

| Opsi | Kemiripan dengan gaya Orca | Biaya utama |
| --- | --- | --- |
| Tauri + xterm.js | Paling mudah: pola komponen web, Lucide, token CSS | Frontend non-Rust, WebView2 |
| `egui` + `alacritty_terminal` | Perlu menggambar komponen sendiri | Render terminal, IME, aksesibilitas |
| `iced` + `alacritty_terminal` | Perlu menggambar komponen sendiri | Sama, ekosistem komponen perlu dinilai |

Orca sendiri memakai Electron, React, dan xterm.js [SRC]. Karena targetnya "mirip Orca", usulan: prototipe Tauri **dan** satu kandidat native di F2, dinilai dengan 6 panel aktif, memori, input Windows, dan kemiripan. PRD saat ini menempatkan Tauri sebagai cadangan; keputusan tetap di F2.

## 10. Keterlacakan MVP

| PRD | Dirancang di |
| --- | --- |
| F-01 validasi config | Dialog error saat buka workspace: baris, field, perbaikan (satu Lead, nama unik, path ada) |
| F-02 profil terpisah | §9.5 |
| F-03 input dan resize | §5 |
| F-04 deteksi status | §6; pola disimpan di config agar bisa diperbarui |
| F-05 pemicu checkpoint | Tugas selesai, limit, tiap N menit (usulan awal 10), dan tombol manual |
| F-06 isi checkpoint | §7, §9.4 |
| F-07 limit | §7 |
| F-08 handoff agent | §7.1; fakta git dan sistem dulu, ringkasan agent menyusul bila responsif |
| F-09 tool hanya Lead | §9.3 |
| F-10 prompt ke worker | §4.5, §9.3 |
| F-11 pelanggaran `owns` | §4.3 |
| F-12 secret | §7.2 |
| F-13 skills per role | Disalin saat start; daftar skill tampil di detail agent |
| F-14 pemulihan state | §9.4 |

Uji penerimaan UI MVP:

1. Tiga agent tampil dengan nama dan status; fokus pindah tanpa membocorkan tombol perintah ke terminal.
2. Simulasi limit menghasilkan teks "Tersimpan" hanya setelah ref `wip` ada.
3. Commit yang digagalkan menampilkan "BELUM tersimpan".
4. Tutup paksa lalu buka: tugas dan checkpoint pulih.
5. Status tetap terbedakan pada tampilan tanpa warna.

## 11. Hal di PRD yang perlu diputuskan

| # | Temuan | Usulan |
| --- | --- | --- |
| 1 | C4 menandai `roster_list` untuk MVP, tetapi daftar A2 butir 6 tidak memuatnya | Masukkan ke A2 |
| 2 | A1 meminta Lead membaca status git, tetapi `git_status` hanya Full | Sertakan fakta git di `checkpoint_read` dan `worker_status` (§9.3) |
| 3 | "Satu branch per agent" dan commit ke `wip/<agent>/<task>` bisa dibaca sebagai perpindahan branch | Index sementara (§7.2) |
| 4 | C1 butir 3 "commit semua perubahan" bertabrakan dengan F-12 | Tulis "semua perubahan selain secret" |
| 5 | Agent yang limit kemungkinan tidak bisa dimintai ringkasan | Jadikan ringkasan agent opsional; minta berkala sebelum limit |
| 6 | Grafik "penggunaan" bergantung pada data opencode | Putuskan setelah M0 |
| 7 | Pertanyaan terbuka C8 (native atau WSL, API opencode) memengaruhi F-02 dan §6 | Selesaikan di M0 sebelum mengunci desain |
| 8 | Wizard tambah agent (B2, user story B3.1) tidak punya fase di roadmap B6 | Tetapkan fasenya |
| 9 | Tab Claude Web dan alur handoff antar-akun (PRD B2, C10) belum punya rancangan tampilan: tab webview, tombol "Kena limit", "Salin prompt pengambilalihan", kotak "Terima hasil" | Rancang di F2 bersama keputusan UI Full; tab ini bukan kartu agent dan tidak punya status otomatis |
| 10 | Mode B handoff (PRD H-06) bertentangan dengan Constitution V karena kredensial berada di sandbox LLM | Hanya Mode A yang dirancang sampai pemilik memutuskan (PRD C8 butir 6) |

## 12. Mockup, brand, dan sistem desain dari FigCraft CLI

Dibuat dengan `figcraft-cli` 0.18.1 ([storytold/figcraft](https://github.com/storytold/figcraft)). Alat ini membuat berkas desain, merender gambar, dan mengekspor variabel. Pada versi ini tidak ditemukan perintah untuk membuat DESIGN.md, jadi teks dokumen ini ditulis terpisah.

![Mockup jendela utama CORA](design/cora-main.png)

### 12.1 Layar yang tersedia

Tiga belas layar dalam satu berkas. Kolom Versi mengikuti batas MVP di `specs/001-cora-mvp/spec.md`: GUI native, wizard, dashboard, papan tugas visual, dan penampil diff berada di luar MVP, jadi layar 01 sampai 07 adalah rancangan versi Full. MVP hanya TUI (layar 09) beserta status dan teks simpan (layar 08). Semua warna terikat ke variabel koleksi `CORA` (mode Dark dan Light), sehingga mode Light cukup diganti per frame.

| Layar | Isi | Rujukan | Versi |
| --- | --- | --- | --- |
| [`01-workspace-dark`](design/screens/01-workspace-dark.png) | Jendela utama: roster, panel Lead dan worker, banner limit, sidebar kanan | §4 | Full |
| [`02-workspace-light`](design/screens/02-workspace-light.png) | Layar yang sama dengan token Light | §8 | Full |
| [`03-tugas-dark`](design/screens/03-tugas-dark.png) | Papan tugas enam kolom | §4.6 | Full |
| [`04-aktivitas-dark`](design/screens/04-aktivitas-dark.png) | Ringkasan hari ini, waktu kerja, riwayat limit, status agent | §4.6 | Full |
| [`05-review-dark`](design/screens/05-review-dark.png) | Daftar branch agent, diff, hasil reviewer, persetujuan merge | §4.6 | Full |
| [`06-wizard-agent-dark`](design/screens/06-wizard-agent-dark.png) | Dialog tambah agent, langkah 3 dari 7 | §4.6 | Full |
| [`07-pengaturan-dark`](design/screens/07-pengaturan-dark.png) | Tema, ukuran font, gerak, tombol awalan TUI | §4.6 | Full |
| [`08-status-dan-dialog-dark`](design/screens/08-status-dan-dialog-dark.png) | Legenda delapan status, teks simpan per keadaan, dialog persetujuan | §6, §7.1 | MVP dan Full |
| [`09-tui-mvp-dark`](design/screens/09-tui-mvp-dark.png) | Tata letak TUI MVP | §5 | MVP |
| [`10-brand-cora`](design/screens/10-brand-cora.png) | Logo, lockup, ikon aplikasi, area aman, alternatif | §13.1 | MVP dan Full |
| [`11-token-cora`](design/screens/11-token-cora.png) | Warna, tipografi, jarak, radius, elevasi, garis, tata letak, gerak | §13.2 | MVP dan Full |
| [`12-komponen-cora`](design/screens/12-komponen-cora.png) | Tombol, input, chip, toggle, tab, kartu agent, banner, dialog | §13.3 | MVP dan Full |
| [`13-ikon-cora`](design/screens/13-ikon-cora.png) | Ikon status, rail, dan 20 ikon umum | §13.4 | MVP dan Full |

### 12.2 Berkas

| Berkas | Isi |
| --- | --- |
| [`design/cora.figcraft`](design/cora.figcraft) | Sumber desain: 13 layar dan variabel warna Dark dan Light |
| [`design/screens/`](design/screens) | Render PNG tiap layar |
| [`design/cora-main.png`](design/cora-main.png) | Salinan layar 01 untuk dokumen ini |
| [`design/tokens.css`](design/tokens.css), [`design/tokens.variables.json`](design/tokens.variables.json) | Token §8 sebagai CSS custom properties dan JSON variabel |
| [`design/brand/`](design/brand) | `cora-mark-dark.svg`, `cora-mark-light.svg`, `cora-lockup-dark.svg`, `cora-lockup-light.svg`, `cora-icon.svg`, `cora-icon-512.png`, `cora.ico` |
| [`design/script.json`](design/script.json) | Langkah FigCraft, dihasilkan `design/gen.py` dari tabel token §8 |

### 12.3 Yang diterapkan dari skill ui-ux-pro-max

Skill [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) dipasang di `.claude/skills/ui-ux-pro-max`. Pencarian desain-sistemnya dipakai sebagai pemeriksa, bukan pengganti token §8: palet dan pola halaman yang disarankannya (pola landing FAQ dan palet slate generik) tidak cocok untuk aplikasi desktop ini, jadi tidak dipakai. Yang diterapkan:

- Status tidak hanya warna: delapan bentuk ikon berbeda ditambah label teks. Diff memakai tanda `+` dan `−` selain warna latar.
- Ikon berbentuk vektor, bukan huruf atau emoji.
- Label field selalu terlihat, bukan hanya placeholder.
- Aksi berisiko meminta persetujuan dengan fokus awal pada Tolak.
- Fokus terlihat: cincin `ring` 2 px pada panel aktif, input, dan tombol.
- Opsi hemat gerak tersedia di Pengaturan.
- Mode Light ditinjau terpisah, bukan hanya membalik warna.

### 12.4 Kontras

Rasio dihitung dari token §8 terhadap `background` dan `panel`. Semua pasangan teks dan ikon status memenuhi 4,5:1.

| Mode | Terendah | Pasangan |
| --- | --- | --- |
| Dark | 5,51 | `idle` di atas `panel` |
| Light | 4,65 | `idle` di atas `panel` |

`foreground` di atas `background`: 16,27 (Dark) dan 17,99 (Light). `muted` di atas `accent` (teks pada kartu terpilih): 5,87 dan 5,42.

### 12.5 Batas

- Mockup statis; animasi (cincin berputar, transisi panel) belum digambar.
- Papan tugas (layar 03) menampilkan enam kolom untuk versi Full. MVP hanya empat status tugas: Antre, Dikerjakan, Terhambat, Selesai (FR-029). Kolom Ditugaskan dan Review ditandai "Full" di mockup.
- Teks "tersimpan" di semua mockup selalu disertai hash commit, sesuai Constitution VI dan FR-021.
- Banner limit (layar 01) mengikuti FR-022: Lead menyarankan penerima, pengguna menyetujui atau memilih sendiri kapan saja, atau menunggu pemulihan.
- Layar 02 hanya mewakili Light; layar lain dalam Dark. Token Light sudah ada, jadi layar lain tinggal diberi mode Light.
- Komponen di layar 12 berupa frame bernama `component/...`, belum komponen FigCraft dengan varian dan properti.
- Font produksi (Geist atau Segoe UI untuk teks, Cascadia Code untuk terminal) tidak terpasang di lingkungan render. Mockup memakai Inter dan DejaVu Sans Mono sebagai pengganti, jadi lebar teks bisa sedikit berbeda.
- Isi terminal dan data (nama tugas, hash commit) adalah contoh.
- Ikon status dan logo adalah gambar khusus CORA. Ikon umum digambar sederhana pada kisi 24; saat implementasi, pakai Lucide bila ada padanannya (§8).
- Wordmark di `cora-lockup-*.svg` berupa teks dengan font Inter. Ubah ke kurva (outline) sebelum dipakai di tempat yang tidak punya font itu.
- Kubus pada logo dan ikon aplikasi di bawah 24 px kehilangan detail inti; uji pada 16 dan 24 px di bilah tugas Windows sebelum final.

Buat ulang dari folder `design/`:

```bash
python3 gen.py
figcraft-cli run script.json --out cora.figcraft
figcraft-cli export cora.figcraft -o screens
cp screens/01-workspace-dark.png cora-main.png
```

`gen.py` juga menulis ulang berkas di `design/brand/` (butuh Pillow).

## 13. Sistem desain CORA

Ringkasan aturan yang digambar di layar 10 sampai 13. Nilai warna ada di §8.

### 13.1 Brand

| Aspek | Aturan |
| --- | --- |
| Nama | CORA. Belum ada kepanjangan resmi |
| Logo utama (A) | Kubus isometrik. Kerangka luar garis `foreground`, tiga sisi berisi `foreground` transparan 5–16%. Inti kubus lebih kecil (0,44 × jari-jari) berwarna `ring` dengan tiga sisi beda terang, **bergeser 12% ke kanan dan 10% ke atas** dari pusat kerangka |
| Orisinalitas | Logo dan ikon digambar sendiri. Logo, maskot, dan ikon Orca tidak dipakai (Constitution, Batasan Proyek) |
| Makna | Kerangka = tim agent, inti = Lead, pergeseran = gerak. Ini usulan, belum diuji |
| Wordmark | `CORA`, Inter SemiBold, jarak huruf +14% |
| Area aman | Sebesar satu jari-jari kubus di semua sisi |
| Ukuran minimum | Mark 16 px, lockup 96 px lebar |
| Varian | Penuh, satu warna aksen, mono. Dark dan Light |
| Dilarang | Memutar kubus, memindah posisi inti, menambah bayangan |
| Alternatif B | Kubus tiga lapis dengan lapisan tengah bergeser ke kanan. Belum dipilih; detailnya hilang di bawah 24 px |

### 13.2 Dasar visual

| Aspek | Nilai |
| --- | --- |
| Tipografi | 28/34 SemiBold angka KPI · 20/26 SemiBold judul layar · 16/22 SemiBold judul kartu dan dialog · 14/20 Medium isi dan nama agent · 13/18 baris padat dan tombol · 12/16 keterangan · 11/14 Medium kapital +8% label kategori · mono 13/20 terminal dan hash |
| Jarak | Kelipatan 4: 4, 8, 12, 16, 24, 32, 48. Celah antar kartu 8, padding panel 16 |
| Radius | 4 key cap · 6 tombol dan input · 8 banner dan kartu kecil · 10 kartu · 12 dialog · penuh chip dan badge |
| Elevasi | 0 garis (kartu, panel) · 1 halus, offset 2, blur 6, hitam 25% (menu, tooltip) · 2 melayang, offset 12, blur 28, hitam 60% (dialog) |
| Garis | `border` 1 px dekoratif · `divider` 1 px pembagi panel · `ring` 2 px fokus |
| Gerak | Transisi panel 150 ms. Mode hemat gerak mematikan animasi; bentuk ikon status tetap |
| Umpan balik | <100 ms tanpa; sampai 1 s tombol nonaktif; 1–3 s spinner; >3 s sebut tahapnya |

### 13.3 Komponen

| Komponen | Keadaan | Aturan |
| --- | --- | --- |
| Tombol | utama, sekunder, ghost, hapus × default, hover, fokus, nonaktif | Satu tombol utama per alur. Batal memakai ghost atau sekunder, tidak berwarna. Hapus hanya untuk tindakan destruktif. Tinggi 28 atau 30, radius 6 |
| Input | default, fokus, error, nonaktif | Label selalu di atas dan terlihat. Error memakai ikon silang dan teks, bukan hanya garis merah. Fokus 2 px `ring` |
| Chip | terpilih, tidak terpilih, mono (path) | Tidak terpilih tetap bergaris `border` agar terbaca sebagai kontrol |
| Toggle dan segmented | aktif, mati | Selalu ada label teks "Aktif" atau "Mati" |
| Key cap | — | Mono 12, radius 4, untuk pintasan |
| Tab | aktif, tidak aktif | Garis `ring` di bawah tab aktif; ikon status di depan nama |
| Rail | default, hover, aktif | Aktif: latar `accent` dan garis `ring` 2 px di tepi kiri. Tooltip setelah 400 ms |
| Kartu agent | idle, bekerja (terpilih), limit, tak terverifikasi, error | Empat baris: nama dan role, fokus, tugas dan status, branch dan commit. Peringatan di luar `owns` sebagai baris kelima |
| Banner | berhasil, peringatan, error, info | Satu aksi di kanan. Pesan sebut hasilnya, mis. "BELUM tersimpan" |
| Dialog | — | Radius 12, elevasi 2. Fokus awal pada tombol aman (Batal atau Tolak) |
| Tooltip, progres, keadaan kosong | — | Progres memakai `working` dan selalu disertai angka atau tahap |

### 13.4 Ikon

| Kelompok | Isi |
| --- | --- |
| Kisi | 24 px, garis 1,5, ujung dan sambungan bulat. Pakai di 16 px; 24 px untuk legenda |
| Status (8) | memulai: busur pendek abu · idle: cincin kosong · bekerja: busur panjang `working` · menunggu: tanda tanya · limit: lingkaran tercoret · error: silang · tak terverifikasi: cincin putus-putus · berhenti: garis |
| Rail (5) | workspace, tugas, aktivitas, review, pengaturan |
| Umum (20) | plus, close, check, warning, lock, search, send, expand, terminal, commit, branch, vault, agent, bell, copy, more, chevron, retry, skills, clock |

Warna ikon mengikuti teks di sekitarnya, kecuali ikon status yang memakai token statusnya.
