"""
levels.py - Data host, level, dan misi Code Farm.

Mau menambah misi? Cukup tambah satu dict di daftar "misi" milik level.
Setiap misi berisi:
  judul, uraian   : teks yang tampil di panel kode
  kode            : kode awal di editor (level 1 berisi bagian kosong ___)
  goal(farm)      : fungsi yang mengecek apakah misi sudah tercapai
  gagal           : pesan kalau kode jalan tapi misi belum tercapai
  reward          : bonus uang kalau misi selesai
  clues           : 3 clue dari host (makin lama makin jelas)
  solusi          : jawaban yang benar (dipakai uji_mandiri.py untuk mengetes)
"""

# Nomor ekspresi pada assets/hosts.png (0-7, urut dari kiri-kanan lalu atas-bawah per host).
# Ketiga host hadir di semua level dan saling ngobrol (lihat percakapan.py).
HOSTS = {
    1: dict(nama="Nayla", gaya="halus", eks=dict(normal=2, senang=1, tawa=4, kaget=3, mikir=5, clue=7, kesal=6, datar=0)),
    2: dict(nama="Letisia", gaya="jelas", eks=dict(normal=0, senang=1, tawa=4, kaget=3, mikir=6, clue=7, kesal=5, datar=5)),
    3: dict(nama="Polin", gaya="jawaban", eks=dict(normal=7, senang=1, tawa=4, kaget=3, mikir=2, clue=7, kesal=5, datar=0)),
}

BEBAS = """from farm import *

# Mode bebas! Kumpulkan uang sampai impian tercapai.
# Tulis kodemu sendiri di bawah ini.

"""
CLUE_BEBAS = [
    "Tanam tanaman yang hasilnya paling mahal, lalu rawat setiap hari dengan for.",
    "Gunakan pupuk(petak) supaya hasil panen jadi 1,5 kali lipat.",
    "Gabungkan beberapa langkah dalam satu fungsi (def) supaya kodemu lebih ringkas.",
]

# ---------------------------------------------------------------- LEVEL 1
L1 = dict(
    nama="Kebun Pemula", mode=0, pemilik=1,
    impian=("Gerobak Panen", 2000000), kode_bebas=BEBAS, clue_bebas=CLUE_BEBAS,
    farm=dict(level=1, uang_awal=500000, aturan=dict(layu_hari=None, lapar_reset=False),
              tanaman=["wortel", "bit", "labu"], kandang=[],
              petak_awal={1: "tertutup", 2: "tertutup", 3: "tertutup"}),
    misi=[
        dict(judul="Buka lahan", reward=50000,
             uraian="Isi bagian kosong untuk membuka lahan di petak nomor 1.",
             kode='from farm import *\n\n# Misi 1: buka lahan di petak nomor 1\n___(1)\n',
             goal=lambda f: f.petak[1]["status"] != "tertutup",
             gagal="Petak 1 masih tertutup.",
             clues=["Fungsi untuk membuka lahan namanya diawali 'buka'.",
                    "Nama fungsinya terdiri dari dua kata yang disambung garis bawah (_).",
                    "Jawabannya: buka_lahan"],
             solusi='from farm import *\nbuka_lahan(1)\n'),
        dict(judul="Tanam wortel", reward=50000,
             uraian="Buka dan tanami petak 1, 2, dan 3 dengan wortel memakai for.",
             kode='from farm import *\n\npetak = [1, 2, 3]\n\n# buka dan tanami semua petak dengan wortel\nfor p in ___:\n    buka_lahan(p)\n    ___(p, "wortel")\n',
             goal=lambda f: all(f.petak[i]["tanaman"] == "wortel" for i in (1, 2, 3)),
             gagal="Belum semua petak (1, 2, 3) ditanami wortel.",
             clues=["Bagian setelah 'in' adalah kumpulan yang diulang. Lihat baris petak = [...].",
                    "Fungsi menanam punya dua isian: nomor petak dan nama tanaman.",
                    "Jawabannya: petak dan tanam"],
             solusi='from farm import *\npetak = [1, 2, 3]\nfor p in petak:\n    buka_lahan(p)\n    tanam(p, "wortel")\n'),
        dict(judul="Siram dan tunggu", reward=100000,
             uraian="Wortel butuh 2 hari. Siram semua petak setiap hari, lalu tunggu.",
             kode='from farm import *\n\npetak = [1, 2, 3]\n\n# wortel butuh 2 hari: siram semua petak setiap hari\nfor hari in range(___):\n    for p in petak:\n        ___(p)\n    tunggu(1)\n',
             goal=lambda f: all(f.petak[i]["status"] == "siap" for i in (1, 2, 3)),
             gagal="Wortel belum siap panen. Pastikan disiram setiap hari selama 2 hari.",
             clues=["range(n) mengulang sebanyak n kali. Berapa hari wortel tumbuh?",
                    "Fungsi untuk memberi air namanya diawali 's'.",
                    "Jawabannya: 2 dan siram"],
             solusi='from farm import *\npetak = [1, 2, 3]\nfor hari in range(2):\n    for p in petak:\n        siram(p)\n    tunggu(1)\n'),
        dict(judul="Panen dan jual", reward=150000,
             uraian="Panen semua petak, lalu jual semua wortelnya.",
             kode='from farm import *\n\npetak = [1, 2, 3]\n\n# panen semua petak lalu jual hasilnya\nfor p in petak:\n    ___(p)\n\n___("wortel")\n',
             goal=lambda f: f.delta("terjual") >= 200000,
             gagal="Hasil panen belum terjual. Jual wortelnya dengan jual(...).",
             clues=["Memanen dan menjual punya fungsi masing-masing.",
                    "Fungsi memanen diawali 'pan', fungsi menjual diawali 'jua'.",
                    "Jawabannya: panen dan jual"],
             solusi='from farm import *\npetak = [1, 2, 3]\nfor p in petak:\n    panen(p)\njual("wortel")\n'),
    ])

# ---------------------------------------------------------------- LEVEL 2
L2 = dict(
    nama="Kebun Berkembang", mode=1, pemilik=2,
    impian=("Rumah Kaca Kecil", 5000000), kode_bebas=BEBAS, clue_bebas=CLUE_BEBAS,
    farm=dict(level=2, uang_awal=1500000, aturan=dict(layu_hari=3, lapar_reset=False),
              tanaman=["wortel", "bit", "labu", "kubis", "gandum"], kandang=["sapi", "domba"],
              petak_awal={1: "kosong", 2: "kosong", 3: "kosong", 4: "tertutup", 5: "tertutup"}),
    misi=[
        dict(judul="Lahan kubis", reward=100000,
             uraian="Tulis kode untuk membuka petak 4 dan 5, lalu tanam kubis di keduanya.",
             kode='from farm import *\n\n# Misi 1: buka petak 4 dan 5, lalu tanam kubis di keduanya.\n# Tulis kodemu sendiri di bawah ini.\n\n',
             goal=lambda f: all(f.petak[i]["tanaman"] == "kubis" for i in (4, 5)),
             gagal="Petak 4 dan 5 belum ditanami kubis.",
             clues=["Kamu butuh pengulangan untuk dua petak: [4, 5].",
                    "Urutannya: buka_lahan dulu, baru tanam.",
                    "for p in [4, 5]: lalu panggil buka_lahan(p) dan tanam(p, \"kubis\")"],
             solusi='from farm import *\nfor p in [4, 5]:\n    buka_lahan(p)\n    tanam(p, "kubis")\n'),
        dict(judul="Kandang sapi", reward=100000,
             uraian="Bangun kandang sapi berisi 2 ekor, lalu beri makan hari ini.",
             kode='from farm import *\n\n# Misi 2: bangun kandang sapi (2 ekor), lalu beri makan sapinya.\n# Tulis kodemu sendiri di bawah ini.\n\n',
             goal=lambda f: "sapi" in f.kandang and f.kandang["sapi"]["jumlah"] >= 2 and f.kandang["sapi"]["kenyang"],
             gagal="Kandang sapi belum ada, atau sapinya belum diberi makan.",
             clues=["Ada fungsi khusus untuk membangun kandang dan memberi makan.",
                    "bangun_kandang(jenis, jumlah) lalu beri_makan(jenis).",
                    "bangun_kandang(\"sapi\", 2) lalu beri_makan(\"sapi\")"],
             solusi='from farm import *\nbangun_kandang("sapi", 2)\nberi_makan("sapi")\n'),
        dict(judul="Rawat kebun", reward=150000,
             uraian="Tanam kubis di petak 1-3. Selama 3 hari siram semua petak dan beri makan sapi. Lalu panen semuanya.",
             kode='from farm import *\n\n# Misi 3: tanam kubis di petak 1 sampai 3.\n# Selama 3 hari: siram semua petak (1-5), beri makan sapi, lalu tunggu 1 hari.\n# Setelah itu panen semua petak dan susu dari kandang sapi.\n\n',
             goal=lambda f: f.stok.get("kubis", 0) >= 25 and f.stok.get("susu", 0) >= 1,
             gagal="Panen belum lengkap: butuh 25 kubis dan minimal 1 susu.",
             clues=["Pakai daftar_petak() untuk mendapat semua nomor petak sekaligus.",
                    "Struktur: for hari in range(3): lalu di dalamnya for p in petak: siram(p).",
                    "Jangan lupa panen(\"sapi\") untuk mengambil susu dari kandang."],
             solusi='from farm import *\npetak = daftar_petak()\nfor p in [1, 2, 3]:\n    tanam(p, "kubis")\nfor hari in range(3):\n    for p in petak:\n        siram(p)\n    beri_makan("sapi")\n    tunggu(1)\nfor p in petak:\n    panen(p)\npanen("sapi")\n'),
        dict(judul="Jual semua", reward=200000,
             uraian="Jual semua hasil panen dan hasil ternak.",
             kode='from farm import *\n\n# Misi 4: jual semua hasil panen dan hasil ternak.\n# Tulis kodemu sendiri di bawah ini.\n\n',
             goal=lambda f: f.delta("terjual") >= 600000,
             gagal="Hasil panen dan ternak belum terjual semua.",
             clues=["Ada fungsi untuk menjual semua hasil panen sekaligus.",
                    "Hasil ternak (susu, wol, telur) dijual dengan fungsi yang berbeda.",
                    "jual_panen() dan jual_ternak()"],
             solusi='from farm import *\njual_panen()\njual_ternak()\n'),
    ])

# ---------------------------------------------------------------- LEVEL 3
L3 = dict(
    nama="Kebun Besar", mode=2, pemilik=3,
    impian=("Traktor Mini", 10000000), kode_bebas=BEBAS, clue_bebas=CLUE_BEBAS,
    farm=dict(level=3, uang_awal=2500000, aturan=dict(layu_hari=2, lapar_reset=True),
              tanaman=["wortel", "bit", "labu", "kubis", "lobak", "gandum", "bunga"],
              kandang=["sapi", "domba", "ayam"],
              petak_awal={1: "kosong", 2: "kosong", 3: "kosong", 4: "kosong",
                          5: "tertutup", 6: "tertutup", 7: "tertutup", 8: "tertutup"}),
    misi=[
        dict(judul="Panen bit", reward=200000,
             uraian="Kode ini punya 2 bug. Temukan dan perbaiki supaya bit berhasil dipanen.",
             kode='from farm import *\n\npetak = [1, 2, 3]\n\nfor p in petak\n    tanam(p, "bit")\n\nfor hari in range(3):\n    for p in petak:\n        siram(p)\n    tunggu(1)\n\nfor i in range(4):\n    panen(petak[i])\n',
             goal=lambda f: f.stok.get("bit", 0) >= 12,
             gagal="Tomat belum terpanen semua (butuh 12).",
             clues=["Baca pesan error paling atas. Baris mana yang disebut?",
                    "Bug 1: baris 'for' kurang sesuatu di ujungnya. Bug 2: petak hanya ada 3.",
                    "Tambahkan ':' di baris 5 dan ganti range(4) jadi range(3)."],
             solusi='from farm import *\npetak = [1, 2, 3]\nfor p in petak:\n    tanam(p, "bit")\nfor hari in range(3):\n    for p in petak:\n        siram(p)\n    tunggu(1)\nfor i in range(3):\n    panen(petak[i])\n'),
        dict(judul="Labu layu", reward=200000,
             uraian="Tidak ada error penulisan, tapi labunya layu. Cari bug logikanya.",
             kode='from farm import *\n\npetak = [1, 2, 3, 4]\n\nfor p in petak:\n    tanam(p, "labu")\n\nfor hari in range(4):\n    for p in petak:\n        print("cek petak", p)\n    siram(p)\n    tunggu(1)\n\nfor p in petak:\n    panen(p)\n',
             goal=lambda f: f.stok.get("labu", 0) >= 12,
             gagal="Labu belum terpanen semua (butuh 12).",
             clues=["Perhatikan pesan 'layu' di konsol. Petak mana saja yang layu?",
                    "Hanya satu petak yang disiram tiap hari. Lihat posisi (indentasi) siram(p).",
                    "Geser siram(p) supaya berada di dalam for p in petak."],
             solusi='from farm import *\npetak = [1, 2, 3, 4]\nfor p in petak:\n    tanam(p, "labu")\nfor hari in range(4):\n    for p in petak:\n        siram(p)\n    tunggu(1)\nfor p in petak:\n    panen(p)\n'),
        dict(judul="Peternakan ayam", reward=250000,
             uraian="Bangun kandang ayam, panen telur, lalu jual. Ada 2 bug di kodenya.",
             kode='from farm import *\n\nbangun_kandang("ayam", 3)\n\nfor hari in range(2):\n    beri_makan("ayam")\n    tunggu(1)\n\npanen("Ayam")\njual("telur", "semua")\n',
             goal=lambda f: f.delta("terjual") >= 150000,
             gagal="Telur belum terjual (butuh minimal Rp 150.000).",
             clues=["Cermati huruf besar dan kecil. Nama hewan ditulis persis seperti di aturan.",
                    "Bug 2: jumlah barang yang dijual harus berupa angka, bukan teks.",
                    "Ganti \"Ayam\" jadi \"ayam\", lalu jual(\"telur\") saja tanpa jumlah."],
             solusi='from farm import *\nbangun_kandang("ayam", 3)\nfor hari in range(2):\n    beri_makan("ayam")\n    tunggu(1)\npanen("ayam")\njual("telur")\n'),
        dict(judul="Kebun otomatis", reward=300000,
             uraian="Fungsi rawat() dipakai untuk 8 petak. Perbaiki 2 bug, lalu jual semua panen.",
             kode='from farm import *\n\ndef rawat(daftar):\n    for p in daftar:\n        if cek_petak(p) = "kosong":\n            tanam(p, "bit")\n        siram(p)\n\npetak = daftar_petak()\nfor p in petak:\n    buka_lahan(p)\n\nfor hari in range(4):\n    rawat(petakk)\n    tunggu(1)\n\nfor p in petak:\n    if cek_petak(p) == "siap":\n        panen(p)\n\njual_panen()\n',
             goal=lambda f: f.delta("terjual") >= 900000,
             gagal="Penjualan belum cukup (butuh minimal Rp 900.000 dari misi ini).",
             clues=["Pesan error pertama menunjuk baris 5. Bandingkan tanda '=' dan '=='.",
                    "Setelah itu, cek ejaan nama list yang dikirim ke rawat().",
                    "Ganti '=' jadi '==' di baris 5, dan petakk jadi petak."],
             solusi='from farm import *\ndef rawat(daftar):\n    for p in daftar:\n        if cek_petak(p) == "kosong":\n            tanam(p, "bit")\n        siram(p)\npetak = daftar_petak()\nfor p in petak:\n    buka_lahan(p)\nfor hari in range(4):\n    rawat(petak)\n    tunggu(1)\nfor p in petak:\n    if cek_petak(p) == "siap":\n        panen(p)\njual_panen()\n'),
    ])

LEVELS = [L1, L2, L3]


def buat_levels(lang=None):
    """Data level sesuai bahasa yang dipilih pemain (Indonesia atau English)."""
    import copy
    import bahasa
    lang = lang or bahasa.lang()
    hasil = copy.deepcopy(LEVELS)
    if lang == "en":
        from levels_en import TEKS
        for lv, en in zip(hasil, TEKS):
            lv["nama"] = en["nama"]
            lv["impian"] = (en["impian"], lv["impian"][1])
            lv["kode_bebas"], lv["clue_bebas"] = en["kode_bebas"], en["clue_bebas"]
            for m, me in zip(lv["misi"], en["misi"]):
                m.update(me)
    return hasil
