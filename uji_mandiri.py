"""
uji_mandiri.py - Mengetes seluruh misi tanpa GUI, dalam bahasa Indonesia DAN English.
Jalankan:  python uji_mandiri.py
Setiap misi dites: kode awal harus GAGAL (belum selesai / ada bug),
solusi harus BERHASIL, lalu semua level harus bisa dituntaskan.
"""
import bahasa
from engine import KuotaClue, Permainan

BOT = {
    "id": ("from farm import *\nfor p in daftar_petak():\n    buka_lahan(p)\n    if cek_petak(p) == 'kosong':\n"
           "        tanam(p, 'labu')\nfor h in range(3):\n    for p in daftar_petak():\n        siram(p)\n    tunggu(1)\n"
           "for p in daftar_petak():\n    if cek_petak(p) == 'siap':\n        panen(p)\njual_panen()\n"),
    "en": ("from farm import *\nfor p in plot_list():\n    open_land(p)\n    if get_plot_status(p) == 'empty':\n"
           "        plant(p, 'pumpkin')\nfor d in range(3):\n    for p in plot_list():\n        water(p)\n    wait(1)\n"
           "for p in plot_list():\n    if get_plot_status(p) == 'ready':\n        harvest(p)\nsell_crops()\n"),
}


def uji(kode_bahasa):
    bahasa.set_lang(kode_bahasa)
    p = Permainan()
    masalah = 0
    print(f"=== Bahasa: {kode_bahasa} ===")
    for lv, cfg in enumerate(p.levels):
        print(f"Level {lv + 1}: {cfg['nama']} | impian: {cfg['impian'][0]} | target {cfg['impian'][1]:,}")
        for no, m in enumerate(cfg["misi"], 1):
            assert p.level == lv and p.misi_idx == no - 1, "urutan misi tidak sesuai"
            awal = p.jalankan(m["kode"])
            gagal_awal = not awal["ok"] or not awal["misi_selesai"]
            ket = awal["error"]["jenis"] if awal["error"] else ("belum tercapai" if gagal_awal else "LANGSUNG LULUS?")
            hasil = p.jalankan(m["solusi"])
            ok = gagal_awal and hasil["misi_selesai"]
            masalah += 0 if ok else 1
            err = hasil["error"]["pesan"] if hasil["error"] else ""
            print(f"  L{lv + 1} M{no} {m['judul']:<20} kode awal: {ket:<16} solusi: {'LULUS' if hasil['misi_selesai'] else 'GAGAL ' + err}")
        siklus = 0
        while not p.tamat and p.level == lv and siklus < 300:
            p.jalankan(BOT[kode_bahasa])
            siklus += 1
        print(f"  level {lv + 1} tuntas lewat mode bebas dalam {siklus} siklus (bot sederhana, 3 hari per siklus)")
    print("Tamat:", p.tamat)
    return masalah == 0 and p.tamat


if __name__ == "__main__":
    hasil = [uji(k) for k in ("id", "en")]
    k = KuotaClue()
    k.data["dipakai"] = {}
    assert k.sisa(1) == 3 and k.pakai(1) and k.pakai(1) and k.pakai(1) and not k.pakai(1)
    print("Kuota clue harian: OK")
    print("SEMUA OK" if all(hasil) else "ADA MASALAH")
