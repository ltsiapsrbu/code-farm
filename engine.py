"""
engine.py - Mesin game Code Farm (tanpa GUI, jadi bisa diuji sendiri).

Isi file ini:
  1. Aturan game   : harga, tanaman, ternak
  2. class Farm    : semua aksi yang bisa dipanggil dari kode Python pemain
  3. Runner        : menjalankan kode pemain dengan aman + menerjemahkan error
  4. class Permainan : alur level, misi, clue harian, dan simpan progres
"""
import builtins
import copy
import datetime
import io
import json
import math
import os
import re
import sys
import types

from bahasa import kenal, nm, rupiah, st, st_kandang, t

# ----------------------------------------------------------------------
# 1. ATURAN GAME
# ----------------------------------------------------------------------
class FarmError(Exception):
    """Kesalahan yang disebabkan aturan game (bukan salah penulisan Python)."""


class WaktuHabis(Exception):
    """Dipakai kalau kode pemain berjalan terlalu lama (loop tanpa akhir)."""


# nama: harga benih, lama tumbuh (hari), jumlah hasil per petak, harga jual per buah
TANAMAN = {
    "wortel": dict(benih=20000, hari=2, hasil=3, jual=25000),
    "bit":    dict(benih=30000, hari=3, hasil=4, jual=30000),
    "kubis":  dict(benih=30000, hari=3, hasil=5, jual=25000),
    "labu":   dict(benih=40000, hari=3, hasil=3, jual=50000),
    "lobak":  dict(benih=25000, hari=2, hasil=4, jual=25000),
    "gandum": dict(benih=25000, hari=4, hasil=6, jual=25000),
    "bunga":  dict(benih=35000, hari=3, hasil=3, jual=40000),
}
# jenis: harga per hewan, biaya pakan per ekor, produk, hari sampai produk jadi, produk per ekor
TERNAK = {
    "sapi":  dict(hewan=250000, pakan=30000, produk="susu",  hari=2, per_ekor=1, jual=100000),
    "domba": dict(hewan=180000, pakan=20000, produk="wol",   hari=3, per_ekor=1, jual=120000),
    "ayam":  dict(hewan=60000,  pakan=5000,  produk="telur", hari=1, per_ekor=2, jual=15000),
}
HARGA_JUAL = {n: d["jual"] for n, d in TANAMAN.items()}
HARGA_JUAL.update({d["produk"]: d["jual"] for d in TERNAK.values()})
PRODUK_TERNAK = [d["produk"] for d in TERNAK.values()]

BIAYA_BUKA = 50000
BIAYA_KANDANG = 200000
BIAYA_PUPUK = 15000
PUPUK_PENGALI = 1.5          # hasil panen x1.5 kalau dipupuk
SEMUA_PETAK = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3, 8: 3}   # nomor petak -> level pembuka


# ----------------------------------------------------------------------
# 2. FARM: keadaan kebun + semua aksi
# ----------------------------------------------------------------------
class Farm:
    def __init__(self, cfg=None, data=None):
        if data is not None:
            for k, v in copy.deepcopy(data).items():
                setattr(self, k, v)
            # kunci petak di JSON berupa teks -> ubah kembali jadi angka
            self.petak = {int(k): v for k, v in self.petak.items()}
        else:
            self.level = cfg["level"]
            self.uang = cfg["uang_awal"]
            self.hari = 1
            self.aturan = dict(cfg["aturan"])
            self.tanaman_ok = list(cfg["tanaman"])
            self.kandang_ok = list(cfg["kandang"])
            self.petak = {i: self._petak_baru(st) for i, st in cfg["petak_awal"].items()}
            self.kandang = {}
            self.stok = {}
            self.stats = {"terjual": 0, "panen": 0, "tanam": 0}
            self.base = dict(self.stats)
        self.events = []

    # --- utilitas ----------------------------------------------------
    @staticmethod
    def _petak_baru(status):
        return dict(status=status, tanaman=None, umur=0, siram=False, kering=0, pupuk=False)

    def to_dict(self):
        d = {k: v for k, v in self.__dict__.items() if k != "events"}
        return copy.deepcopy(d)

    def mulai_misi(self):
        self.base = dict(self.stats)

    def delta(self, kunci):
        return self.stats[kunci] - self.base[kunci]

    def view(self):
        """Ringkasan keadaan untuk digambar GUI."""
        petak = {}
        for i, lv in SEMUA_PETAK.items():
            if i in self.petak:
                p = self.petak[i]
                petak[i] = dict(tersedia=True, level=lv, status=p["status"], tanaman=p["tanaman"],
                                umur=p["umur"], siram=p["siram"], pupuk=p["pupuk"],
                                hari_tumbuh=TANAMAN[p["tanaman"]]["hari"] if p["tanaman"] else 0)
            else:
                petak[i] = dict(tersedia=False, level=lv, status="terkunci", tanaman=None,
                                umur=0, siram=False, pupuk=False, hari_tumbuh=0)
        return dict(uang=self.uang, hari=self.hari, petak=petak,
                    kandang=copy.deepcopy(self.kandang), stok=dict(self.stok))

    def emit(self, teks, jenis="info", pos=None, kecil=""):
        self.events.append(dict(teks=teks, jenis=jenis, pos=pos, kecil=kecil, view=self.view()))

    def _bayar(self, jumlah):
        if self.uang < jumlah:
            raise FarmError(t("uang_kurang", butuh=rupiah(jumlah), punya=rupiah(self.uang)))
        self.uang -= jumlah

    def _petak_ke(self, n):
        if isinstance(n, bool) or not isinstance(n, int):
            raise FarmError(t("petak_angka", n=n))
        if n not in self.petak:
            ada = ", ".join(str(i) for i in sorted(self.petak))
            raise FarmError(t("petak_tidak_ada", n=n, ada=ada))
        return self.petak[n]

    def _jenis_ternak(self, jenis):
        """Menerima nama hewan dalam bahasa Indonesia atau English."""
        if not isinstance(jenis, str):
            raise FarmError(t("hewan_teks"))
        k = kenal(jenis)
        if k not in TERNAK:
            raise FarmError(t("hewan_tak_dikenal", j=jenis, opsi=", ".join(nm(x) for x in TERNAK)))
        return k

    # --- aksi 1: membuka lahan ---------------------------------------
    def buka_lahan(self, petak):
        p = self._petak_ke(petak)
        if p["status"] != "tertutup":
            self.emit(t("sudah_terbuka", n=petak), "info", ("petak", petak))
            return
        self._bayar(BIAYA_BUKA)
        p["status"] = "kosong"
        self.emit(t("buka_ok", n=petak, biaya=rupiah(BIAYA_BUKA)), "buka", ("petak", petak), f"-{rupiah(BIAYA_BUKA)}")

    # --- aksi 2: menanam ---------------------------------------------
    def tanam(self, petak, tanaman):
        p = self._petak_ke(petak)
        if not isinstance(tanaman, str):
            raise FarmError(t("tanaman_teks"))
        k = kenal(tanaman)
        if k not in TANAMAN:
            raise FarmError(t("tanaman_tak_dikenal", c=tanaman, opsi=", ".join(nm(x) for x in TANAMAN)))
        if k not in self.tanaman_ok:
            raise FarmError(t("tanaman_terkunci", c=nm(k)))
        if p["status"] == "tertutup":
            raise FarmError(t("petak_tertutup", n=petak))
        if p["status"] in ("tumbuh", "siap"):
            raise FarmError(t("sudah_ditanami", n=petak, c=nm(p["tanaman"])))
        harga = TANAMAN[k]["benih"]
        self._bayar(harga)
        p.update(status="tumbuh", tanaman=k, umur=0, siram=False, kering=0, pupuk=False)
        self.stats["tanam"] += 1
        self.emit(t("tanam_ok", c=nm(k), n=petak, biaya=rupiah(harga)), "tanam", ("petak", petak), f"-{rupiah(harga)}")

    # --- aksi 3: memberi pupuk ---------------------------------------
    def pupuk(self, petak):
        p = self._petak_ke(petak)
        if p["status"] != "tumbuh":
            raise FarmError(t("pupuk_tak_bisa", n=petak))
        if p["pupuk"]:
            self.emit(t("sudah_dipupuk", n=petak), "info", ("petak", petak))
            return
        self._bayar(BIAYA_PUPUK)
        p["pupuk"] = True
        self.emit(t("pupuk_ok", n=petak), "pupuk", ("petak", petak), f"-{rupiah(BIAYA_PUPUK)}")

    # --- aksi 4: menyiram --------------------------------------------
    def siram(self, petak):
        p = self._petak_ke(petak)
        if p["status"] == "tertutup":
            raise FarmError(t("petak_tertutup", n=petak))
        if p["status"] in ("kosong", "layu"):
            self.emit(t("air_terbuang", n=petak), "warn", ("petak", petak))
            return
        p["siram"] = True
        self.emit(t("siram_ok", n=petak), "siram", ("petak", petak), t("kecil_siram"))

    # --- aksi 5: memanen (petak atau kandang) -------------------------
    def panen(self, target):
        if isinstance(target, str):
            return self._panen_kandang(target)
        p = self._petak_ke(target)
        st_ = p["status"]
        if st_ == "tertutup":
            raise FarmError(t("panen_tertutup", n=target))
        if st_ == "kosong":
            raise FarmError(t("panen_kosong", n=target))
        if st_ == "layu":
            raise FarmError(t("panen_layu", n=target))
        if st_ == "tumbuh":
            raise FarmError(t("panen_belum", n=target, umur=p["umur"], hari=TANAMAN[p["tanaman"]]["hari"]))
        nama = p["tanaman"]
        jumlah = TANAMAN[nama]["hasil"]
        if p["pupuk"]:
            jumlah = math.ceil(jumlah * PUPUK_PENGALI)
        self.stok[nama] = self.stok.get(nama, 0) + jumlah
        self.stats["panen"] += jumlah
        self.petak[target] = self._petak_baru("kosong")
        self.emit(t("panen_ok", jumlah=jumlah, c=nm(nama), n=target), "panen", ("petak", target), f"+{jumlah} {nm(nama)}")
        return jumlah

    def _panen_kandang(self, jenis):
        jenis = self._jenis_ternak(jenis)
        if jenis not in self.kandang:
            raise FarmError(t("kandang_belum", j=nm(jenis)))
        k = self.kandang[jenis]
        produk = TERNAK[jenis]["produk"]
        if k["produk_siap"] <= 0:
            raise FarmError(t("produk_belum", j=nm(jenis), p=nm(produk)))
        jumlah = k["produk_siap"]
        k["produk_siap"] = 0
        self.stok[produk] = self.stok.get(produk, 0) + jumlah
        self.stats["panen"] += jumlah
        self.emit(t("ambil_ok", jumlah=jumlah, p=nm(produk), j=nm(jenis)), "panen", ("kandang", jenis), f"+{jumlah} {nm(produk)}")
        return jumlah

    # --- aksi 6 dan 9: menjual (hasil panen maupun hasil ternak) -------
    def jual(self, item, jumlah=None):
        if not isinstance(item, str):
            raise FarmError(t("barang_teks"))
        k = kenal(item)
        if k not in HARGA_JUAL:
            raise FarmError(t("barang_tak_dikenal", b=item, opsi=", ".join(nm(x) for x in HARGA_JUAL)))
        ada = self.stok.get(k, 0)
        if jumlah is None:
            jumlah = ada
        elif isinstance(jumlah, bool) or not isinstance(jumlah, int):
            raise TypeError(t("jumlah_angka", j=jumlah))
        if ada == 0:
            raise FarmError(t("tak_punya", b=nm(k)))
        if jumlah <= 0:
            raise FarmError(t("jumlah_positif"))
        if jumlah > ada:
            raise FarmError(t("stok_kurang", b=nm(k), ada=ada, j=jumlah))
        total = jumlah * HARGA_JUAL[k]
        self.stok[k] = ada - jumlah
        self.uang += total
        self.stats["terjual"] += total
        self.emit(t("jual_ok", j=jumlah, b=nm(k), total=rupiah(total)), "jual", None, f"+{rupiah(total)}")
        return total

    def _jual_semua(self, daftar, label):
        total = 0
        for item in daftar:
            if self.stok.get(item, 0) > 0:
                total += self.jual(item)
        if total == 0:
            self.emit(t("jual_kosong", label=label), "warn")
        return total

    def jual_panen(self):
        """Jual semua hasil panen tanaman."""
        return self._jual_semua(list(TANAMAN), t("label_panen"))

    def jual_ternak(self):
        """Jual semua hasil ternak (susu, wol, telur)."""
        return self._jual_semua(PRODUK_TERNAK, t("label_ternak"))

    # --- aksi 7: membangun kandang -------------------------------------
    def bangun_kandang(self, jenis, jumlah=2):
        jenis = self._jenis_ternak(jenis)
        if jenis not in self.kandang_ok:
            raise FarmError(t("kandang_terkunci", j=nm(jenis)))
        if jenis in self.kandang:
            raise FarmError(t("kandang_ada", j=nm(jenis)))
        if isinstance(jumlah, bool) or not isinstance(jumlah, int) or not 1 <= jumlah <= 5:
            raise FarmError(t("jumlah_hewan"))
        biaya = BIAYA_KANDANG + TERNAK[jenis]["hewan"] * jumlah
        self._bayar(biaya)
        self.kandang[jenis] = dict(jumlah=jumlah, kenyang=False, progres=0, produk_siap=0)
        self.emit(t("bangun_ok", j=nm(jenis), n=jumlah, biaya=rupiah(biaya)), "bangun", ("kandang", jenis), f"-{rupiah(biaya)}")

    # --- aksi 8: memberi makan -----------------------------------------
    def beri_makan(self, jenis):
        jenis = self._jenis_ternak(jenis)
        if jenis not in self.kandang:
            raise FarmError(t("kandang_belum", j=nm(jenis)))
        k = self.kandang[jenis]
        if k["kenyang"]:
            self.emit(t("sudah_kenyang", j=nm(jenis)), "info", ("kandang", jenis))
            return
        biaya = TERNAK[jenis]["pakan"] * k["jumlah"]
        self._bayar(biaya)
        k["kenyang"] = True
        self.emit(t("makan_ok", n=k["jumlah"], j=nm(jenis), biaya=rupiah(biaya)), "makan", ("kandang", jenis), f"-{rupiah(biaya)}")

    # --- waktu ----------------------------------------------------------
    def tunggu(self, hari=1):
        if isinstance(hari, bool) or not isinstance(hari, int) or not 1 <= hari <= 7:
            raise FarmError(t("tunggu_range"))
        for _ in range(hari):
            self._lewat_sehari()
        return self.hari

    def _lewat_sehari(self):
        layu_hari = self.aturan.get("layu_hari")
        for n, p in self.petak.items():
            if p["status"] == "tumbuh":
                if p["siram"]:
                    p["umur"] += 1
                    p["kering"] = 0
                else:
                    p["kering"] += 1
                    if layu_hari and p["kering"] >= layu_hari:
                        p["status"] = "layu"
                        self.emit(t("layu_event", n=n), "buruk", ("petak", n), t("layu_kecil"))
                        p["siram"] = False
                        continue
                if p["umur"] >= TANAMAN[p["tanaman"]]["hari"]:
                    p["status"] = "siap"
            p["siram"] = False
        for jenis, k in self.kandang.items():
            data = TERNAK[jenis]
            if k["kenyang"]:
                k["progres"] += 1
                if k["progres"] >= data["hari"]:
                    k["progres"] = 0
                    k["produk_siap"] += k["jumlah"] * data["per_ekor"]
                    self.emit(t("produk_event", j=nm(jenis), p=nm(data["produk"])), "ok", ("kandang", jenis),
                              t("produk_kecil", p=nm(data["produk"])))
            elif self.aturan.get("lapar_reset"):
                k["progres"] = 0
            k["kenyang"] = False
        self.hari += 1
        self.emit(t("hari_event", n=self.hari), "hari", None, t("hari_kecil", n=self.hari))

    # --- fungsi untuk mengecek keadaan ------------------------------------
    def cek_uang(self):
        return self.uang

    def cek_stok(self, item=None):
        if item is None:
            return {nm(k): v for k, v in self.stok.items()}
        return self.stok.get(kenal(item), 0)

    def cek_petak(self, petak):
        """Status petak: tertutup / kosong / tumbuh / siap / layu (closed / empty / growing / ready / wilted)."""
        return st(self._petak_ke(petak)["status"])

    def cek_kandang(self, jenis):
        """Status kandang: belum_ada / lapar / kenyang (none / hungry / full)."""
        jenis = self._jenis_ternak(jenis)
        if jenis not in self.kandang:
            return st_kandang("belum_ada")
        return st_kandang("kenyang" if self.kandang[jenis]["kenyang"] else "lapar")

    def daftar_petak(self):
        return sorted(self.petak)

    def hari_ini(self):
        return self.hari

    def status(self):
        print(t("status_hari", h=self.hari, u=rupiah(self.uang)))
        for n in sorted(self.petak):
            p = self.petak[n]
            isi = t("isi_tumbuh", c=nm(p["tanaman"]), u=p["umur"]) if p["tanaman"] else "-"
            print(t("status_petak", n=n, st=st(p["status"]), isi=isi))
        for jenis, k in self.kandang.items():
            print(t("status_kandang", j=nm(jenis), n=k["jumlah"], p=k["produk_siap"]))
        print(t("status_stok", s=self.cek_stok() if self.stok else t("stok_kosong")))


NAMA_API = ["buka_lahan", "tanam", "pupuk", "siram", "panen", "jual", "jual_panen", "jual_ternak",
            "bangun_kandang", "beri_makan", "tunggu", "cek_uang", "cek_stok", "cek_petak",
            "cek_kandang", "daftar_petak", "hari_ini", "status"]
# nama perintah dalam bahasa Inggris (bisa dipakai di bahasa mana pun)
API_EN = {"open_land": "buka_lahan", "plant": "tanam", "fertilize": "pupuk", "water": "siram", "harvest": "panen",
          "sell": "jual", "sell_crops": "jual_panen", "sell_livestock": "jual_ternak", "build_barn": "bangun_kandang",
          "feed": "beri_makan", "wait": "tunggu", "get_money": "cek_uang", "get_stock": "cek_stok",
          "get_plot_status": "cek_petak", "get_barn_status": "cek_kandang", "plot_list": "daftar_petak", "today": "hari_ini"}
SEMUA_API = NAMA_API + list(API_EN)


# ----------------------------------------------------------------------
# 3. RUNNER: menjalankan kode pemain
# ----------------------------------------------------------------------
_BUILTIN_AMAN = ["abs", "all", "any", "bool", "chr", "dict", "divmod", "enumerate", "filter", "float",
                 "int", "isinstance", "len", "list", "map", "max", "min", "object", "ord", "pow",
                 "print", "range", "repr", "reversed", "round", "set", "sorted", "str", "sum", "super",
                 "tuple", "zip", "Exception", "ValueError", "TypeError", "IndexError", "KeyError",
                 "ZeroDivisionError", "NameError", "AttributeError", "__build_class__"]


class _Konsol(io.TextIOBase):
    """Menangkap print() pemain supaya muncul di konsol game."""

    def __init__(self, farm):
        self.farm, self.buf = farm, ""

    def write(self, s):
        self.buf += s
        while "\n" in self.buf:
            baris, self.buf = self.buf.split("\n", 1)
            self.farm.emit(baris, "print")
        return len(s)

    def flush(self):
        if self.buf:
            self.farm.emit(self.buf, "print")
            self.buf = ""


def _terjemah_syntax(e):
    m = (e.msg or "").lower()
    if "expected ':'" in m:
        return t("syn_titikdua")
    if "maybe you meant '=='" in m:
        return t("syn_sama")
    if "unterminated string" in m:
        return t("syn_kutip")
    if "was never closed" in m:
        return t("syn_kurung")
    if "indent" in m:
        return t("syn_indent")
    return t("syn_umum", m=e.msg)


def _error(jenis, baris, pesan, kode):
    teks = ""
    if baris and 1 <= baris <= len(kode.splitlines()):
        teks = kode.splitlines()[baris - 1].strip()
    return dict(jenis=jenis, baris=baris, pesan=pesan, kode_baris=teks)


def jalankan_kode(farm, kode, batas_langkah=200000):
    """Menjalankan kode pemain pada `farm`. Mengembalikan dict(ok, error)."""
    farm.events = []
    # 1. bagian kosong (___) belum diisi
    for no, baris in enumerate(kode.splitlines(), 1):
        if re.search(r"_{3,}", baris):
            return dict(ok=False, error=_error("Kosong", no, t("kosong_blank"), kode))
    # 2. salah penulisan
    try:
        objek = compile(kode, "<kode>", "exec")
    except SyntaxError as e:
        return dict(ok=False, error=_error("SyntaxError", e.lineno, _terjemah_syntax(e), kode))

    api = {n: getattr(farm, n) for n in NAMA_API}
    api.update({en: getattr(farm, idn) for en, idn in API_EN.items()})
    modul = types.ModuleType("farm")
    for n, f in api.items():
        setattr(modul, n, f)
    modul.FarmError = FarmError
    modul.__all__ = list(api) + ["FarmError"]

    def impor(nama, globals=None, locals=None, fromlist=(), level=0):
        if nama == "farm":
            return modul
        if nama in ("math", "random"):
            return __import__(nama, globals, locals, fromlist, level)
        raise ImportError(t("modul_dilarang", n=nama))

    aman = {n: getattr(builtins, n) for n in _BUILTIN_AMAN if hasattr(builtins, n)}
    aman["__import__"] = impor
    ruang = {"__builtins__": aman, "__name__": "__kode__"}

    hitung = [0]

    def pelacak(frame, event, arg):
        if frame.f_code.co_filename != "<kode>":
            return None

        def lokal(frame, event, arg):
            if event == "line":
                hitung[0] += 1
                if hitung[0] > batas_langkah:
                    raise WaktuHabis(t("waktu_habis"))
            return lokal
        return lokal

    stdout_lama, trace_lama = sys.stdout, sys.gettrace()
    konsol = _Konsol(farm)
    sys.stdout = konsol
    sys.settrace(pelacak)
    try:
        exec(objek, ruang)
        hasil = dict(ok=True, error=None)
    except BaseException as e:   # semua kesalahan pemain ditangkap
        if isinstance(e, (KeyboardInterrupt, SystemExit)):
            raise
        baris, tb = None, e.__traceback__
        while tb:
            if tb.tb_frame.f_code.co_filename == "<kode>":
                baris = tb.tb_lineno
            tb = tb.tb_next
        nama = type(e).__name__
        if isinstance(e, FarmError):
            pesan, nama = str(e), "Aturan Game"
        elif isinstance(e, NameError):
            pesan = t("name_error", n=getattr(e, "name", "?"))
        elif isinstance(e, IndexError):
            pesan = t("index_error")
        elif isinstance(e, WaktuHabis):
            pesan = str(e)
        else:
            pesan = str(e)
        hasil = dict(ok=False, error=_error(nama, baris, pesan, kode))
    finally:
        sys.settrace(trace_lama)
        sys.stdout = stdout_lama
        konsol.flush()
    return hasil


# ----------------------------------------------------------------------
# 4. PERMAINAN: level, misi, clue harian, simpan progres
# ----------------------------------------------------------------------
BATAS_CLUE_HARIAN = 3


class KuotaClue:
    """Jatah clue per host per hari (hari sungguhan, reset tiap ganti tanggal)."""

    def __init__(self, path=None, batas=BATAS_CLUE_HARIAN):
        self.path, self.batas = path, batas
        self.data = {"tanggal": self._hari(), "dipakai": {}}
        if path and os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    self.data = json.load(f)
            except (OSError, ValueError):
                pass
        self._segarkan()

    @staticmethod
    def _hari():
        return datetime.date.today().isoformat()

    def _segarkan(self):
        if self.data.get("tanggal") != self._hari():
            self.data = {"tanggal": self._hari(), "dipakai": {}}

    def sisa(self, host):
        self._segarkan()
        return max(0, self.batas - self.data["dipakai"].get(str(host), 0))

    def pakai(self, host):
        if self.sisa(host) <= 0:
            return False
        self.data["dipakai"][str(host)] = self.data["dipakai"].get(str(host), 0) + 1
        if self.path:
            try:
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump(self.data, f)
            except OSError:
                pass
        return True


class Permainan:
    def __init__(self, path_simpan=None, path_kuota=None):
        from levels import buat_levels
        self.levels = buat_levels()
        self.path_simpan = path_simpan
        self.kuota = KuotaClue(path_kuota)
        self.level = 0
        self.misi_idx = 0
        self.bebas = False
        self.tamat = False
        self.clue_idx = 0
        self.farm = None
        if not self._muat():
            self.mulai_level(0)

    # --- akses data ---------------------------------------------------
    @property
    def cfg(self):
        return self.levels[min(self.level, len(self.levels) - 1)]

    @property
    def misi(self):
        if self.bebas or self.tamat:
            return None
        return self.cfg["misi"][self.misi_idx]

    def mulai_level(self, i):
        self.level, self.misi_idx, self.bebas, self.clue_idx = i, 0, False, 0
        self.farm = Farm(cfg=self.levels[i]["farm"])
        self.farm.mulai_misi()
        self._simpan()

    def mode(self):
        return self.cfg["mode"]

    def kode_awal(self):
        if self.tamat:
            return t("tamat_kode")
        if self.bebas:
            return self.cfg["kode_bebas"]
        return self.misi["kode"]

    def info_misi(self):
        """(nomor misi, total misi, judul, uraian)"""
        total = len(self.cfg["misi"])
        if self.tamat:
            return total, total, t("info_tamat"), t("info_tamat_u")
        if self.bebas:
            return total, total, t("info_bebas"), t("info_bebas_u", t=rupiah(self.cfg["impian"][1]), n=self.cfg["impian"][0])
        m = self.misi
        return self.misi_idx + 1, total, m["judul"], m["uraian"]

    # --- clue dari host ---------------------------------------------------
    GAYA_CLUE = {1: 0, 2: 1, 3: 2}      # Nayla: petunjuk halus, Letisia: lebih jelas, Polin: hampir jawaban

    def minta_clue(self, host_no):
        if self.tamat:
            return dict(teks=None, sisa=0, habis=False)
        if self.kuota.sisa(host_no) <= 0:
            return dict(teks=None, sisa=0, habis=True)
        daftar = self.cfg["clue_bebas"] if self.bebas else self.misi["clues"]
        teks = daftar[min(self.GAYA_CLUE[host_no], len(daftar) - 1)]
        self.kuota.pakai(host_no)
        return dict(teks=teks, sisa=self.kuota.sisa(host_no), habis=False)

    def sisa_clue(self, host_no):
        return self.kuota.sisa(host_no)

    # --- menjalankan kode -------------------------------------------------
    def jalankan(self, kode):
        kerja = Farm(data=self.farm.to_dict())
        hasil = jalankan_kode(kerja, kode)
        res = dict(ok=hasil["ok"], error=hasil["error"], events=kerja.events, misi_selesai=False,
                   bonus=0, level_naik=False, tamat=False, goal_gagal=None, view=None)
        if hasil["ok"]:
            if self.bebas:
                self.farm = kerja
            else:
                m = self.misi
                if m["goal"](kerja):
                    res["misi_selesai"], res["bonus"] = True, m["reward"]
                    kerja.uang += m["reward"]
                    kerja.emit(t("misi_ev", b=rupiah(m["reward"])), "bonus", None, f"+{rupiah(m['reward'])}")
                    kerja.mulai_misi()
                    self.farm = kerja
                    self.misi_idx += 1
                    self.clue_idx = 0
                    if self.misi_idx >= len(self.cfg["misi"]):
                        self.bebas = True
                else:
                    res["goal_gagal"] = m["gagal"]
            if self.bebas and self.farm.uang >= self.cfg["impian"][1]:
                res["level_naik"] = True
                if self.level + 1 >= len(self.levels):
                    self.tamat, res["tamat"] = True, True
                else:
                    self.mulai_level(self.level + 1)
        self._simpan()
        res["view"] = self.farm.view()
        return res

    # --- simpan / muat progres -----------------------------------------------
    def _simpan(self):
        if not self.path_simpan:
            return
        data = dict(level=self.level, misi_idx=self.misi_idx, bebas=self.bebas, tamat=self.tamat,
                    clue_idx=self.clue_idx, farm=self.farm.to_dict())
        try:
            with open(self.path_simpan, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except OSError:
            pass

    def _muat(self):
        if not self.path_simpan or not os.path.exists(self.path_simpan):
            return False
        try:
            with open(self.path_simpan, encoding="utf-8") as f:
                d = json.load(f)
            self.level, self.misi_idx = d["level"], d["misi_idx"]
            self.bebas, self.tamat, self.clue_idx = d["bebas"], d["tamat"], d["clue_idx"]
            self.farm = Farm(data=d["farm"])
            return True
        except (OSError, ValueError, KeyError):
            return False

    def hapus_progres(self):
        if self.path_simpan and os.path.exists(self.path_simpan):
            os.remove(self.path_simpan)
        self.tamat = False
        self.mulai_level(0)
