import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as mpatches
import matplotlib.lines as mlines

# ── Data WHO Weight-for-Age (0-60 bulan) ──────────────────
# Sumber: WHO Child Growth Standards
WHO = {
    "L": {
        "neg3":   [2.1,2.9,3.8,4.4,4.8,5.3,5.7,5.9,6.2,6.4,6.6,6.9,7.0,7.1,7.2,7.4,7.5,7.7,7.9,8.0,8.1,8.2,8.4,8.5,8.6,8.8,8.9,9.0,9.1,9.2,9.4,9.5,9.6,9.7,9.8,9.9,10.0,10.1,10.2,10.3,10.4,10.5,10.6,10.7,10.8,10.9,11.0,11.1,11.2,11.3,11.4,11.5,11.6,11.7,11.8,11.9,12.0,12.1,12.2,12.3,12.4],
        "neg2":   [2.5,3.4,4.3,5.0,5.5,6.0,6.4,6.7,7.0,7.1,7.4,7.6,7.8,7.9,8.1,8.3,8.4,8.6,8.8,9.0,9.1,9.2,9.4,9.5,9.7,9.8,10.0,10.1,10.2,10.4,10.5,10.7,10.8,10.9,11.0,11.2,11.3,11.4,11.5,11.6,11.8,11.9,12.0,12.1,12.2,12.4,12.5,12.6,12.7,12.8,13.0,13.1,13.2,13.3,13.4,13.5,13.7,13.8,13.9,14.0,14.1],
        "median": [3.3,4.5,5.6,6.4,7.0,7.5,7.9,8.3,8.6,8.9,9.2,9.4,9.6,9.9,10.1,10.3,10.5,10.7,10.9,11.1,11.3,11.5,11.8,12.0,12.2,12.4,12.5,12.7,12.9,13.1,13.3,13.5,13.7,13.8,14.0,14.2,14.3,14.5,14.7,14.8,15.0,15.2,15.3,15.5,15.7,15.8,16.0,16.2,16.3,16.5,16.7,16.8,17.0,17.2,17.3,17.5,17.7,17.8,18.0,18.2,18.3],
        "pos2":   [4.4,5.8,7.1,8.0,8.7,9.3,9.8,10.3,10.7,11.0,11.4,11.7,12.0,12.3,12.6,12.8,13.1,13.4,13.7,13.9,14.2,14.5,14.7,15.0,15.3,15.5,15.8,16.1,16.3,16.5,16.8,17.0,17.3,17.5,17.8,18.0,18.3,18.5,18.8,19.0,19.3,19.5,19.7,20.0,20.2,20.5,20.7,21.0,21.2,21.4,21.7,21.9,22.1,22.4,22.6,22.9,23.1,23.3,23.6,23.8,24.0],
        "pos3":   [5.0,6.6,8.0,9.0,9.7,10.4,10.9,11.4,11.9,12.3,12.7,13.0,13.3,13.7,14.0,14.3,14.6,14.9,15.3,15.6,15.9,16.2,16.5,16.8,17.1,17.5,17.8,18.1,18.4,18.6,18.9,19.2,19.5,19.8,20.1,20.4,20.7,21.0,21.3,21.6,21.9,22.1,22.4,22.7,23.0,23.3,23.6,23.9,24.2,24.5,24.8,25.1,25.3,25.6,25.9,26.2,26.5,26.8,27.0,27.3,27.6],
    },
    "P": {
        "neg3":   [2.0,2.7,3.4,4.0,4.4,4.8,5.1,5.3,5.6,5.8,6.0,6.1,6.3,6.4,6.6,6.7,6.9,7.0,7.2,7.3,7.5,7.6,7.8,7.9,8.1,8.2,8.4,8.5,8.6,8.8,8.9,9.0,9.2,9.3,9.4,9.5,9.6,9.7,9.8,9.9,10.0,10.1,10.2,10.3,10.4,10.5,10.6,10.7,10.8,10.9,11.0,11.1,11.2,11.3,11.4,11.5,11.6,11.7,11.8,11.9,12.0],
        "neg2":   [2.4,3.2,3.9,4.5,5.0,5.4,5.7,6.0,6.3,6.5,6.7,6.9,7.0,7.2,7.4,7.6,7.7,7.9,8.1,8.2,8.4,8.6,8.7,8.9,9.0,9.2,9.4,9.5,9.7,9.8,10.0,10.2,10.3,10.5,10.6,10.7,10.8,10.9,11.1,11.2,11.3,11.4,11.5,11.7,11.8,11.9,12.0,12.1,12.2,12.3,12.5,12.6,12.7,12.8,12.9,13.0,13.2,13.3,13.4,13.5,13.6],
        "median": [3.2,4.2,5.1,5.8,6.4,6.9,7.3,7.6,7.9,8.2,8.5,8.7,8.9,9.2,9.4,9.6,9.8,10.0,10.2,10.4,10.6,10.9,11.1,11.3,11.5,11.7,11.9,12.1,12.4,12.6,12.8,13.0,13.1,13.3,13.5,13.7,13.9,14.0,14.2,14.4,14.6,14.7,14.9,15.1,15.3,15.4,15.6,15.8,15.9,16.1,16.3,16.4,16.6,16.8,16.9,17.1,17.3,17.5,17.6,17.8,18.0],
        "pos2":   [4.2,5.5,6.6,7.5,8.2,8.8,9.3,9.8,10.2,10.5,10.9,11.2,11.5,11.8,12.1,12.4,12.6,12.9,13.2,13.5,13.7,14.0,14.3,14.6,14.8,15.2,15.5,15.7,16.0,16.3,16.5,16.8,17.1,17.3,17.6,17.9,18.1,18.4,18.7,18.9,19.2,19.4,19.7,20.0,20.2,20.4,20.7,21.0,21.2,21.5,21.7,22.0,22.3,22.5,22.8,23.1,23.3,23.6,23.9,24.2,24.4],
        "pos3":   [4.8,6.2,7.5,8.5,9.3,10.0,10.6,11.1,11.6,12.0,12.4,12.8,13.1,13.5,13.9,14.2,14.5,14.9,15.2,15.5,15.9,16.2,16.6,16.9,17.2,17.6,17.9,18.3,18.6,19.0,19.3,19.6,19.9,20.2,20.6,20.9,21.2,21.5,21.8,22.2,22.5,22.8,23.1,23.4,23.7,24.0,24.4,24.7,25.0,25.3,25.6,26.0,26.3,26.6,27.0,27.3,27.6,28.0,28.3,28.6,29.0],
    }
}

def status_gizi(umur, berat, jenis_kelamin):
    jk  = "L" if jenis_kelamin.lower().startswith("l") else "P"
    idx = min(int(umur), 60)
    w   = WHO[jk]
    if   berat < w["neg3"][idx]:  return "Gizi Buruk"
    elif berat < w["neg2"][idx]:  return "Gizi Kurang"
    elif berat <= w["pos2"][idx]: return "Normal"
    elif berat <= w["pos3"][idx]: return "Gizi Lebih"
    else:                         return "Obesitas"

def buat_grafik(nama, jenis_kelamin, riwayat, frame_tk):
    """Menggambar grafik KMS ke dalam frame tkinter."""
    jk   = "L" if jenis_kelamin.lower().startswith("l") else "P"
    w    = WHO[jk]
    x    = list(range(61))

    # Hapus widget lama
    for widget in frame_tk.winfo_children():
        widget.destroy()

    fig = Figure(figsize=(8, 5), dpi=95)
    ax  = fig.add_subplot(111)

    # Zona warna latar
    ax.fill_between(x, w["pos3"], [30]*61, color="#ffcccc", alpha=0.5)
    ax.fill_between(x, w["pos2"], w["pos3"], color="#ffe0b2", alpha=0.5)
    ax.fill_between(x, w["neg2"], w["pos2"], color="#c8e6c9", alpha=0.5)
    ax.fill_between(x, w["neg3"], w["neg2"], color="#ffe0b2", alpha=0.5)
    ax.fill_between(x, [0]*61,   w["neg3"], color="#ffcccc", alpha=0.5)

    # Garis kurva WHO
    ax.plot(x, w["pos3"],  color="#e53935", linewidth=1.2, linestyle="--")
    ax.plot(x, w["pos2"],  color="#fb8c00", linewidth=1.5, linestyle="-")
    ax.plot(x, w["median"],color="#2e7d32", linewidth=2.5, linestyle="-")
    ax.plot(x, w["neg2"],  color="#fb8c00", linewidth=1.5, linestyle="-")
    ax.plot(x, w["neg3"],  color="#e53935", linewidth=1.2, linestyle="--")

    # Label garis di sisi kanan
    for label, key, col in [
        ("+3SD", "pos3",   "#e53935"),
        ("+2SD", "pos2",   "#fb8c00"),
        ("  0",  "median", "#2e7d32"),
        ("-2SD", "neg2",   "#fb8c00"),
        ("-3SD", "neg3",   "#e53935"),
    ]:
        ax.text(60.3, w[key][60], label, color=col,
                fontsize=8, va="center", fontweight="bold")

    # Plot titik pengukuran anak
    WARNA_STATUS = {
        "Gizi Buruk":  "#e53935",
        "Gizi Kurang": "#fb8c00",
        "Normal":      "#2e7d32",
        "Gizi Lebih":  "#fb8c00",
        "Obesitas":    "#e53935",
    }
    if riwayat:
        usia_list  = [r["umur_bulan"]  for r in riwayat]
        berat_list = [r["berat_badan"] for r in riwayat]

        # Garis penghubung
        ax.plot(usia_list, berat_list,
                color="#5c6bc0", linewidth=2, zorder=4, alpha=0.7)

        # Titik per pengukuran
        for u, b in zip(usia_list, berat_list):
            st = status_gizi(u, b, jenis_kelamin)
            c  = WARNA_STATUS.get(st, "#5c6bc0")
            ax.scatter(u, b, color=c, s=70, zorder=5,
                       edgecolors="white", linewidths=1.2)
            ax.annotate(f"{b:.1f}", xy=(u, b),
                        xytext=(3, 5), textcoords="offset points",
                        fontsize=7, color="#333")

    # Tampilan sumbu
    ax.set_xlim(0, 62)
    ax.set_ylim(0, 30)
    ax.set_xticks(range(0, 61, 6))
    ax.set_yticks(range(0, 31, 2))
    ax.set_xlabel("Umur (Bulan)", fontsize=9)
    ax.set_ylabel("Berat Badan (kg)", fontsize=9)
    jk_str = "Laki-laki" if jk == "L" else "Perempuan"
    ax.set_title(f"Grafik KMS  –  {nama}  ({jk_str})",
                 fontsize=11, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.3)
    ax.tick_params(labelsize=8)

    # Legend sederhana
    legend_items = [
        mpatches.Patch(color="#c8e6c9", label="Normal"),
        mpatches.Patch(color="#ffe0b2", label="Gizi Lebih/Kurang"),
        mpatches.Patch(color="#ffcccc", label="Obesitas/Gizi Buruk"),
        mlines.Line2D([], [], color="#2e7d32", linewidth=2, label="Median"),
        mlines.Line2D([], [], color="#fb8c00", linewidth=1.5, label="±2 SD"),
        mlines.Line2D([], [], color="#e53935", linewidth=1.2,
                      linestyle="--", label="±3 SD"),
    ]
    ax.legend(handles=legend_items, loc="upper left",
              fontsize=7, ncol=2, framealpha=0.85)

    fig.tight_layout()

    # Tempel ke frame tkinter
    canvas = FigureCanvasTkAgg(fig, master=frame_tk)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    return canvas