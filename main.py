import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from database import (
    init_db, tambah_anak, get_semua_anak, get_anak,
    hapus_anak, tambah_pengukuran, get_pengukuran,
    hapus_pengukuran, hitung_umur_bulan
)
from grafik import buat_grafik, status_gizi

# ── Warna & Font ──────────────────────────────────────────
BG      = "#f5f6fa"
SIDEBAR = "#1e3a5f"
PANEL   = "#ffffff"
BIRU    = "#1565c0"
MERAH   = "#c62828"
HIJAU   = "#2e7d32"
TEKS    = "#212121"
MUTED   = "#757575"
BORDER  = "#e0e0e0"

F_JUDUL = ("Helvetica", 15, "bold")
F_SUB   = ("Helvetica", 11, "bold")
F_NORM  = ("Helvetica", 10)
F_KECIL = ("Helvetica", 9)

STATUS_WARNA = {
    "Gizi Buruk":  "#c62828",
    "Gizi Kurang": "#e65100",
    "Normal":      "#2e7d32",
    "Gizi Lebih":  "#e65100",
    "Obesitas":    "#c62828",
}

# ── Helper ────────────────────────────────────────────────
def tombol(parent, teks, aksi, bg=None, **kw):
    bg = bg or BIRU
    b  = tk.Button(parent, text=teks, command=aksi,
                   bg=bg, fg="white", relief="flat",
                   font=("Helvetica",10,"bold"),
                   padx=10, pady=4, cursor="hand2", **kw)
    b.bind("<Enter>", lambda e: b.config(bg="#0d47a1" if bg==BIRU else bg))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b

def label_entry(parent, baris, teks, lebar=20):
    tk.Label(parent, text=teks, bg=PANEL, fg=TEKS,
             font=F_NORM, anchor="w").grid(
                 row=baris, column=0, sticky="w", padx=(0,8), pady=3)
    e = ttk.Entry(parent, font=F_NORM, width=lebar)
    e.grid(row=baris, column=1, sticky="ew", pady=3)
    return e


# ══════════════════════════════════════════════════════════
# HALAMAN DAFTAR ANAK
# ══════════════════════════════════════════════════════════
class HalamanDaftar(tk.Frame):
    def __init__(self, master, cb_detail):
        super().__init__(master, bg=BG)
        self.cb_detail = cb_detail
        self._ui()

    def _ui(self):
        # Header
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=20, pady=(18,10))
        tk.Label(hdr, text="Daftar Pasien Anak",
                 font=F_JUDUL, bg=BG, fg=TEKS).pack(side="left")
        tombol(hdr, "+ Tambah Anak",
               self._form_tambah).pack(side="right")

        # Tabel
        wrap = tk.Frame(self, bg=PANEL,
                        highlightbackground=BORDER, highlightthickness=1)
        wrap.pack(fill="both", expand=True, padx=20)

        cols = ("ID", "Nama Anak", "Jenis Kelamin",
                "Tanggal Lahir", "Orang Tua", "Jml Ukur")
        self.tabel = ttk.Treeview(wrap, columns=cols,
                                   show="headings", height=16)
        for c, w in zip(cols, (40,180,110,110,160,80)):
            self.tabel.heading(c, text=c)
            self.tabel.column(c, width=w, anchor="center")

        sb = ttk.Scrollbar(wrap, orient="vertical",
                            command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=sb.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tabel.bind("<Double-1>", lambda e: self._detail())

        # Tombol bawah
        bawah = tk.Frame(self, bg=BG)
        bawah.pack(fill="x", padx=20, pady=8)
        tombol(bawah, "Buka Detail / Grafik",
               self._detail).pack(side="left", padx=(0,8))
        tombol(bawah, "Hapus Anak",
               self._hapus, bg=MERAH).pack(side="left")
        tombol(bawah, "Refresh",
               self.muat, bg=MUTED).pack(side="right")

        self.muat()

    def muat(self):
        for r in self.tabel.get_children():
            self.tabel.delete(r)
        for a in get_semua_anak():
            jml = len(get_pengukuran(a["id"]))
            self.tabel.insert("", "end", values=(
                a["id"], a["nama"], a["jenis_kelamin"],
                a["tanggal_lahir"], a["nama_ortu"] or "-", jml
            ))

    def _detail(self):
        sel = self.tabel.selection()
        if not sel:
            messagebox.showwarning("Pilih dulu",
                "Pilih anak dari daftar terlebih dahulu.")
            return
        self.cb_detail(self.tabel.item(sel[0])["values"][0])

    def _hapus(self):
        sel = self.tabel.selection()
        if not sel:
            return
        nama = self.tabel.item(sel[0])["values"][1]
        if messagebox.askyesno("Hapus",
                f"Hapus '{nama}' beserta semua riwayatnya?"):
            hapus_anak(self.tabel.item(sel[0])["values"][0])
            self.muat()

    def _form_tambah(self):
        FormTambah(self, on_simpan=self.muat)


# ══════════════════════════════════════════════════════════
# DIALOG TAMBAH ANAK
# ══════════════════════════════════════════════════════════
class FormTambah(tk.Toplevel):
    def __init__(self, parent, on_simpan=None):
        super().__init__(parent)
        self.on_simpan = on_simpan
        self.title("Tambah Anak Baru")
        self.resizable(False, False)
        self.configure(bg=PANEL)
        self.grab_set()
        self._ui()
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - self.winfo_width())  // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _ui(self):
        tk.Label(self, text="Data Anak Baru", font=F_SUB,
                 bg=PANEL, fg=TEKS).grid(
                     row=0, column=0, columnspan=2,
                     padx=24, pady=(20,10), sticky="w")

        frm = tk.Frame(self, bg=PANEL)
        frm.grid(row=1, column=0, padx=24, sticky="ew")
        frm.columnconfigure(1, weight=1)

        self.e_nama = label_entry(frm, 0, "Nama Anak *")
        self.e_ortu = label_entry(frm, 1, "Nama Orang Tua")

        # Tanggal lahir
        tk.Label(frm, text="Tanggal Lahir *", bg=PANEL,
                 fg=TEKS, font=F_NORM, anchor="w").grid(
                     row=2, column=0, sticky="w", padx=(0,8), pady=3)
        tgl = tk.Frame(frm, bg=PANEL)
        tgl.grid(row=2, column=1, sticky="w", pady=3)
        self.sp_tgl = tk.Spinbox(tgl, from_=1,    to=31,   width=3, font=F_NORM)
        self.sp_bln = tk.Spinbox(tgl, from_=1,    to=12,   width=3, font=F_NORM)
        self.sp_thn = tk.Spinbox(tgl, from_=2015, to=2025, width=5, font=F_NORM)
        self.sp_tgl.pack(side="left")
        tk.Label(tgl, text="/", bg=PANEL).pack(side="left")
        self.sp_bln.pack(side="left")
        tk.Label(tgl, text="/", bg=PANEL).pack(side="left")
        self.sp_thn.pack(side="left")
        tk.Label(tgl, text=" tgl/bln/thn", bg=PANEL,
                 fg=MUTED, font=F_KECIL).pack(side="left")

        # Jenis kelamin
        tk.Label(frm, text="Jenis Kelamin *", bg=PANEL,
                 fg=TEKS, font=F_NORM, anchor="w").grid(
                     row=3, column=0, sticky="w", padx=(0,8), pady=3)
        self.var_jk = tk.StringVar(value="Laki-laki")
        jk = tk.Frame(frm, bg=PANEL)
        jk.grid(row=3, column=1, sticky="w", pady=3)
        for v in ("Laki-laki", "Perempuan"):
            tk.Radiobutton(jk, text=v, variable=self.var_jk,
                           value=v, bg=PANEL,
                           font=F_NORM).pack(side="left", padx=(0,10))

        # Tombol
        btn = tk.Frame(self, bg=PANEL)
        btn.grid(row=2, column=0, padx=24, pady=(10,20), sticky="e")
        tombol(btn, "Batal",  self.destroy, bg=MUTED).pack(side="left", padx=(0,8))
        tombol(btn, "Simpan", self._simpan).pack(side="left")

    def _simpan(self):
        nama = self.e_nama.get().strip()
        if not nama:
            messagebox.showerror("Error", "Nama anak wajib diisi!", parent=self)
            return
        try:
            tgl = f"{int(self.sp_thn.get()):04d}-{int(self.sp_bln.get()):02d}-{int(self.sp_tgl.get()):02d}"
            datetime.strptime(tgl, "%Y-%m-%d")
        except:
            messagebox.showerror("Error", "Tanggal tidak valid!", parent=self)
            return
        tambah_anak(nama, self.var_jk.get(), tgl, self.e_ortu.get())
        messagebox.showinfo("Berhasil", f"Data '{nama}' tersimpan!", parent=self)
        if self.on_simpan:
            self.on_simpan()
        self.destroy()


# ══════════════════════════════════════════════════════════
# HALAMAN DETAIL ANAK + GRAFIK
# ══════════════════════════════════════════════════════════
class HalamanDetail(tk.Frame):
    def __init__(self, master, id_anak, cb_kembali):
        super().__init__(master, bg=BG)
        self.id_anak    = id_anak
        self.cb_kembali = cb_kembali
        self._ui()

    def _ui(self):
        anak = get_anak(self.id_anak)
        if not anak:
            return

        # Header
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=20, pady=(14,8))
        tombol(hdr, "← Kembali",
               self.cb_kembali, bg=MUTED).pack(side="left")
        tk.Label(hdr, text=f"Detail : {anak['nama']}",
                 font=F_JUDUL, bg=BG, fg=TEKS).pack(
                     side="left", padx=14)

        # Body: kiri | kanan
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0,16))
        body.columnconfigure(0, minsize=260)
        body.columnconfigure(1, weight=1)

        # ── PANEL KIRI ───────────────────────────
        kiri = tk.Frame(body, bg=PANEL,
                        highlightbackground=BORDER, highlightthickness=1)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0,10))

        # Info singkat
        tk.Label(kiri, text="Info Anak", font=F_SUB,
                 bg=PANEL, fg=TEKS).pack(anchor="w", padx=14, pady=(12,4))
        umur = hitung_umur_bulan(anak["tanggal_lahir"])
        for lab, val in [
            ("Nama",     anak["nama"]),
            ("JK",       anak["jenis_kelamin"]),
            ("Lahir",    anak["tanggal_lahir"]),
            ("Umur",     f"{umur} bulan"),
            ("Ortu",     anak["nama_ortu"] or "-"),
        ]:
            brs = tk.Frame(kiri, bg=PANEL)
            brs.pack(fill="x", padx=14, pady=1)
            tk.Label(brs, text=f"{lab}:", width=7, anchor="w",
                     bg=PANEL, fg=MUTED, font=F_KECIL).pack(side="left")
            tk.Label(brs, text=val, anchor="w",
                     bg=PANEL, fg=TEKS, font=F_NORM).pack(side="left")

        ttk.Separator(kiri).pack(fill="x", padx=10, pady=8)

        # ── Form Input Pengukuran ─────────────────
        tk.Label(kiri, text="Input Pengukuran", font=F_SUB,
                 bg=PANEL, fg=TEKS).pack(anchor="w", padx=14, pady=(0,6))

        frm = tk.Frame(kiri, bg=PANEL)
        frm.pack(fill="x", padx=14)
        frm.columnconfigure(1, weight=1)

        # Umur bulan
        tk.Label(frm, text="Umur (bulan)*", bg=PANEL,
                 fg=TEKS, font=F_NORM, anchor="w").grid(
                     row=0, column=0, sticky="w", padx=(0,8), pady=4)
        self.e_umur = ttk.Spinbox(frm, from_=0, to=60,
                                   width=8, font=F_NORM)
        self.e_umur.set(str(umur))
        self.e_umur.grid(row=0, column=1, sticky="ew", pady=4)

        # Berat badan
        tk.Label(frm, text="Berat Badan (kg)*", bg=PANEL,
                 fg=TEKS, font=F_NORM, anchor="w").grid(
                     row=1, column=0, sticky="w", padx=(0,8), pady=4)
        self.e_berat = ttk.Entry(frm, font=F_NORM)
        self.e_berat.grid(row=1, column=1, sticky="ew", pady=4)

        # Tanggal ukur
        tk.Label(frm, text="Tanggal Ukur*", bg=PANEL,
                 fg=TEKS, font=F_NORM, anchor="w").grid(
                     row=2, column=0, sticky="w", padx=(0,8), pady=4)
        self.e_tgl = ttk.Entry(frm, font=F_NORM)
        self.e_tgl.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.e_tgl.grid(row=2, column=1, sticky="ew", pady=4)

        tk.Label(frm, text="Format: YYYY-MM-DD",
                 bg=PANEL, fg=MUTED, font=F_KECIL).grid(
                     row=3, column=1, sticky="w")

        tombol(kiri, "Simpan Pengukuran",
               self._simpan).pack(fill="x", padx=14, pady=(10,4))
        tombol(kiri, "Ekspor Grafik PNG",
               self._ekspor, bg=HIJAU).pack(fill="x", padx=14, pady=(0,14))

        # ── PANEL KANAN ──────────────────────────
        kanan = tk.Frame(body, bg=PANEL,
                         highlightbackground=BORDER, highlightthickness=1)
        kanan.grid(row=0, column=1, sticky="nsew")

        nb = ttk.Notebook(kanan)
        nb.pack(fill="both", expand=True)

        self.tab_grafik  = tk.Frame(nb, bg=PANEL)
        self.tab_riwayat = tk.Frame(nb, bg=PANEL)
        nb.add(self.tab_grafik,  text="  Grafik KMS  ")
        nb.add(self.tab_riwayat, text="  Riwayat  ")

        self._muat_grafik()
        self._muat_riwayat()

    def _muat_grafik(self):
        anak    = get_anak(self.id_anak)
        riwayat = [dict(r) for r in get_pengukuran(self.id_anak)]
        buat_grafik(anak["nama"], anak["jenis_kelamin"],
                    riwayat, self.tab_grafik)

    def _muat_riwayat(self):
        for w in self.tab_riwayat.winfo_children():
            w.destroy()

        anak    = get_anak(self.id_anak)
        riwayat = get_pengukuran(self.id_anak)

        cols = ("ID","Tanggal","Umur(bl)","Berat(kg)","Status Gizi")
        tbl  = ttk.Treeview(self.tab_riwayat, columns=cols,
                              show="headings", height=14)
        for c, w in zip(cols, (40,110,80,80,120)):
            tbl.heading(c, text=c)
            tbl.column(c, width=w, anchor="center")

        for r in riwayat:
            st = status_gizi(r["umur_bulan"], r["berat_badan"],
                             anak["jenis_kelamin"])
            tbl.insert("", "end", values=(
                r["id"], r["tanggal_ukur"],
                r["umur_bulan"], f"{r['berat_badan']:.1f}", st
            ), tags=(st,))

        for st, warna in STATUS_WARNA.items():
            tbl.tag_configure(st, foreground=warna)

        sb = ttk.Scrollbar(self.tab_riwayat, orient="vertical",
                            command=tbl.yview)
        tbl.configure(yscrollcommand=sb.set)
        tbl.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        bawah = tk.Frame(self.tab_riwayat, bg=PANEL)
        bawah.pack(fill="x", padx=10, pady=6)

        def _hapus():
            sel = tbl.selection()
            if not sel:
                return
            if messagebox.askyesno("Hapus", "Hapus data pengukuran ini?"):
                hapus_pengukuran(tbl.item(sel[0])["values"][0])
                self._muat_riwayat()
                self._muat_grafik()

        tombol(bawah, "Hapus Pengukuran Terpilih",
               _hapus, bg=MERAH).pack(side="left")

    def _simpan(self):
        # Validasi umur
        try:
            umur = int(self.e_umur.get())
            if not (0 <= umur <= 60):
                raise ValueError
        except:
            messagebox.showerror("Error",
                "Umur harus angka antara 0–60 bulan!")
            return

        # Validasi berat
        try:
            berat = float(self.e_berat.get().replace(",", "."))
            if berat <= 0:
                raise ValueError
        except:
            messagebox.showerror("Error",
                "Berat badan harus angka positif!\nContoh: 12.5")
            return

        # Validasi tanggal
        tgl = self.e_tgl.get().strip()
        try:
            datetime.strptime(tgl, "%Y-%m-%d")
        except:
            messagebox.showerror("Error",
                "Format tanggal salah!\nGunakan: YYYY-MM-DD\nContoh: 2024-06-15")
            return

        tambah_pengukuran(self.id_anak, umur, berat, tgl)

        self._muat_grafik()
        self._muat_riwayat()
        self.e_berat.delete(0, "end")

        anak = get_anak(self.id_anak)
        st   = status_gizi(umur, berat, anak["jenis_kelamin"])
        messagebox.showinfo("Tersimpan!",
            f"Pengukuran berhasil disimpan!\n\n"
            f"Nama  : {anak['nama']}\n"
            f"Umur  : {umur} bulan\n"
            f"Berat : {berat} kg\n"
            f"Status: {st}")

    def _ekspor(self):
        from grafik import buat_grafik as _bg
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import matplotlib
        matplotlib.use("TkAgg")

        anak    = get_anak(self.id_anak)
        riwayat = [dict(r) for r in get_pengukuran(self.id_anak)]
        if not riwayat:
            messagebox.showwarning("Kosong",
                "Belum ada data pengukuran.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG","*.png")],
            initialfile=f"KMS_{anak['nama'].replace(' ','_')}.png"
        )
        if not path:
            return

        # Buat figure baru khusus untuk disimpan
        from grafik import WHO, status_gizi
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
        import matplotlib.lines as mlines

        jk = "L" if anak["jenis_kelamin"].lower().startswith("l") else "P"
        w  = WHO[jk]
        x  = list(range(61))

        fig, ax = plt.subplots(figsize=(12, 7))
        ax.fill_between(x, w["pos3"], [30]*61, color="#ffcccc", alpha=0.5)
        ax.fill_between(x, w["pos2"], w["pos3"], color="#ffe0b2", alpha=0.5)
        ax.fill_between(x, w["neg2"], w["pos2"], color="#c8e6c9", alpha=0.5)
        ax.fill_between(x, w["neg3"], w["neg2"], color="#ffe0b2", alpha=0.5)
        ax.fill_between(x, [0]*61,   w["neg3"], color="#ffcccc", alpha=0.5)
        ax.plot(x, w["pos3"],  color="#e53935", lw=1.2, ls="--")
        ax.plot(x, w["pos2"],  color="#fb8c00", lw=1.5)
        ax.plot(x, w["median"],color="#2e7d32", lw=2.5)
        ax.plot(x, w["neg2"],  color="#fb8c00", lw=1.5)
        ax.plot(x, w["neg3"],  color="#e53935", lw=1.2, ls="--")

        if riwayat:
            ux = [r["umur_bulan"]  for r in riwayat]
            by = [r["berat_badan"] for r in riwayat]
            ax.plot(ux, by, color="#5c6bc0", lw=2, alpha=0.7)
            for u, b in zip(ux, by):
                ax.scatter(u, b, color="#5c6bc0", s=80,
                           edgecolors="white", lw=1.2, zorder=5)

        ax.set_xlim(0, 62); ax.set_ylim(0, 30)
        ax.set_xticks(range(0,61,6)); ax.set_yticks(range(0,31,2))
        ax.set_xlabel("Umur (Bulan)"); ax.set_ylabel("Berat Badan (kg)")
        ax.set_title(f"Grafik KMS – {anak['nama']}", fontsize=13, fontweight="bold")
        ax.grid(True, linestyle="--", alpha=0.3)
        fig.tight_layout()
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        messagebox.showinfo("Berhasil", f"Grafik disimpan!\n{path}")


# ══════════════════════════════════════════════════════════
# APP UTAMA
# ══════════════════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("KIA-Smart Tracker – Digital KMS")
        self.geometry("1100x680")
        self.minsize(900, 580)
        self.configure(bg=BG)
        init_db()
        self._frame = None
        self._layout()
        self._halaman("daftar")

    def _layout(self):
        # Sidebar
        sb = tk.Frame(self, bg=SIDEBAR, width=190)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        tk.Label(sb, text="🏥 KIA-Smart\n    Tracker",
                 font=("Helvetica",13,"bold"),
                 bg=SIDEBAR, fg="white",
                 justify="center").pack(pady=(24,4))
        tk.Label(sb, text="Digital KMS",
                 font=F_KECIL, bg=SIDEBAR,
                 fg="#90caf9").pack(pady=(0,16))
        ttk.Separator(sb).pack(fill="x", padx=14)

        for teks, key in [("👶  Daftar Pasien", "daftar"),
                           ("ℹ️   Tentang",       "tentang")]:
            btn = tk.Button(sb, text=teks, anchor="w",
                            bg=SIDEBAR, fg="white",
                            activebackground="#2d5a8e",
                            relief="flat", cursor="hand2",
                            font=F_NORM, padx=18, pady=9,
                            command=lambda k=key: self._halaman(k))
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e,b=btn: b.config(bg="#2d5a8e"))
            btn.bind("<Leave>", lambda e,b=btn: b.config(bg=SIDEBAR))

        tk.Label(sb, text="v1.0 | Python & Tkinter",
                 font=("Helvetica",8), bg=SIDEBAR,
                 fg="#78909c").pack(side="bottom", pady=10)

        # Area konten
        self.konten = tk.Frame(self, bg=BG)
        self.konten.pack(side="left", fill="both", expand=True)

    def _halaman(self, nama, id_anak=None):
        if self._frame:
            self._frame.destroy()

        if nama == "daftar":
            f = HalamanDaftar(
                self.konten,
                cb_detail=lambda id: self._halaman("detail", id)
            )
        elif nama == "detail" and id_anak:
            f = HalamanDetail(
                self.konten, id_anak,
                cb_kembali=lambda: self._halaman("daftar")
            )
        elif nama == "tentang":
            f = tk.Frame(self.konten, bg=BG)
            kotak = tk.Frame(f, bg=PANEL,
                             highlightbackground=BORDER,
                             highlightthickness=1)
            kotak.place(relx=0.5, rely=0.5, anchor="center",
                        width=460, height=300)
            tk.Label(kotak, text="KIA-Smart Tracker",
                     font=("Helvetica",18,"bold"),
                     bg=PANEL, fg=BIRU).pack(pady=(28,4))
            tk.Label(kotak,
                text=(
                    "Aplikasi Digital KMS berbasis Python\n\n"
                    "• Pendataan anak & riwayat pengukuran\n"
                    "• Grafik KMS otomatis (WHO Z-Score)\n"
                    "• Penilaian status gizi otomatis\n"
                    "• Ekspor grafik ke PNG\n"
                    "• Database SQLite lokal\n\n"
                    "Teknologi: Python · Tkinter · Matplotlib · SQLite"
                ),
                font=F_NORM, bg=PANEL, fg=TEKS,
                justify="left").pack(padx=30)
        else:
            return

        f.pack(fill="both", expand=True)
        self._frame = f


if __name__ == "__main__":
    app = App()
    app.mainloop()