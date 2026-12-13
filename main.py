"""
Code Farm - game bertani sambil belajar Python (pygame).
Jalankan:  python main.py        (butuh:  pip install pygame)
"""
import math
import os
import random

import pygame

import json

import percakapan as pc_id
import percakapan_en as pc_en
from bahasa import lang, set_lang, t
from assets import Aset
from editor import Editor
from engine import Permainan, rupiah
from levels import HOSTS
from bahasa import nm
from obrolan import NAMA, WARNA, Obrolan, bungkus, dalam
from world import RUMAH, WH, WW, World

LW, LH = 1280, 720                       # resolusi logika game (jendela boleh diubah ukurannya)
ATAS, KIRI = 52, 440
DUNIA_X, DUNIA_Y = KIRI, ATAS
BASE = os.path.dirname(os.path.abspath(__file__))

COKELAT, COKELAT_TUA, KREM, EMAS = (138, 90, 43), (74, 47, 26), (251, 241, 214), (255, 215, 94)
PANEL, HIJAU = (30, 36, 48), (76, 175, 80)
SNIPPET_ID = [("buka_lahan(1)", "Membuka lahan"), ('tanam(1, "wortel")', "Menanam"), ("pupuk(1)", "Memberi pupuk"),
           ("siram(1)", "Menyiram"), ("panen(1)", "Memanen petak"), ('panen("sapi")', "Panen kandang"),
           ('jual("wortel")', "Menjual"), ("jual_panen()", "Jual semua panen"), ("jual_ternak()", "Jual semua ternak"),
           ('bangun_kandang("sapi", 2)', "Bangun kandang"), ('beri_makan("sapi")', "Memberi makan"),
           ("tunggu(1)", "Menunggu 1 hari"), ("for p in daftar_petak():", "Ulangi semua petak"), ("status()", "Lihat status")]
SNIPPET_EN = [("open_land(1)", "Open land"), ('plant(1, "carrot")', "Plant"), ("fertilize(1)", "Fertilize"),
              ("water(1)", "Water"), ("harvest(1)", "Harvest plot"), ('harvest("cow")', "Harvest barn"),
              ('sell("carrot")', "Sell"), ("sell_crops()", "Sell all crops"), ("sell_livestock()", "Sell all livestock"),
              ('build_barn("cow", 2)', "Build barn"), ('feed("cow")', "Feed animals"),
              ("wait(1)", "Wait 1 day"), ("for p in plot_list():", "Loop over all plots"), ("status()", "Show status")]
WARNA_KONSOL = {"ok": (155, 226, 138), "err": (255, 138, 128), "info": (143, 155, 179), "aksi": (230, 233, 239),
                "hari": (130, 170, 255), "print": (255, 215, 94), "warn": (255, 204, 128)}
JENIS_KONSOL = {"buka": "aksi", "tanam": "aksi", "pupuk": "aksi", "siram": "aksi", "makan": "aksi", "bangun": "aksi",
                "panen": "ok", "jual": "ok", "bonus": "ok", "ok": "ok", "warn": "warn", "info": "info",
                "buruk": "err", "hari": "hari", "print": "print"}
DURASI = {"buka": 0.7, "tanam": 0.7, "siram": 0.65, "pupuk": 0.65, "panen": 0.85, "jual": 1.0, "bangun": 1.2,
          "makan": 1.0, "hari": 1.0, "bonus": 0.9, "buruk": 0.7, "ok": 0.5}


def font(nama, ukuran, tebal=False):
    try:
        return pygame.font.SysFont(nama, ukuran, bold=tebal)
    except Exception:
        return pygame.font.Font(None, ukuran + 6)


class App:
    def __init__(self):
        try:                                       # Windows: pakai ukuran piksel asli (tidak kabur)
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
        pygame.init()
        pygame.key.set_repeat(350, 32)
        info = pygame.display.Info()
        skala = min(1.0, 0.82 * info.current_w / LW, 0.82 * info.current_h / LH) if info.current_w > 0 else 0.75
        ukuran = (max(800, int(LW * skala)), max(450, int(LH * skala)))
        self.layar = pygame.display.set_mode(ukuran, pygame.RESIZABLE)
        pygame.display.set_caption("Code Farm")
        self.v = pygame.Surface((LW, LH))
        self.jam = pygame.time.Clock()
        self.skala, self.ofs = 1.0, (0, 0)

        ui = "segoeui,arial,helvetica,dejavusans"
        self.f = dict(kecil=font(ui, 12, True), sedang=font(ui, 14), tebal=font(ui, 14, True), judul=font(ui, 16, True),
                      logo=font(ui, 26, True), besar=font(ui, 20, True), raksasa=font(ui, 64, True),
                      kode=font("consolas,dejavusansmono,couriernew,menlo", 15),
                      konsol=font("consolas,dejavusansmono,couriernew,menlo", 13), kecil2=font(ui, 11, True))
        self.jalan, self.t = True, 0.0
        self.aset = Aset()
        self.pilih_bahasa()
        self.pc = pc_en if lang() == "en" else pc_id
        self.snip = SNIPPET_EN if lang() == "en" else SNIPPET_ID
        self.game = Permainan(os.path.join(BASE, "save.json"), os.path.join(BASE, "kuota_clue.json"))
        self.world = World(self.aset, self.f)
        self.editor = Editor((10, 166, 420, 296), self.f["kode"])
        self.rng = random.Random()
        self.eks = {1: "normal", 2: "normal", 3: "normal"}     # ekspresi tiap host saat ini
        self.ob = Obrolan(self)
        self.konsol, self.konsol_scroll = [], 0
        self.laci = False
        self.sibuk, self.antrean, self.fase, self.cur, self.timer = False, [], None, None, 0.0
        self.res = None
        self.kecepatan = 1
        self.dialog, self.toast = None, ("", 0.0)
        self.koin = []
        self.gagal, self.terpicu = 0, set()
        self.idle, self.idle_batas, self.eks_diam = 0.0, self.rng.uniform(40, 65), 0.0
        self.uang_tampil = self.game.farm.uang
        self.view_hud = self.game.farm.view()
        self.dt, self.tip = 1 / 60, None
        self.muat_misi(sapa=True, instan=True)

    # ------------------------------------------------------------ bantu
    def idx_eks(self, h, kunci):
        e = HOSTS[h]["eks"]
        return e.get(kunci, e["normal"])

    def potret(self):
        """Menyimpan info level/misi yang tampil, supaya tidak berubah di tengah animasi."""
        g = self.game
        self.tp = dict(cfg=g.cfg, level=g.level, info=g.info_misi(), mode=g.mode(), bebas=g.bebas, tamat=g.tamat)

    def ctx(self):
        cfg, info = self.tp["cfg"], self.tp["info"]
        nama, target = cfg["impian"]
        return dict(impian=nama, target=rupiah(target), pemilik=NAMA[cfg["pemilik"]], uang=rupiah(self.view_hud["uang"]),
                    judul=info[2], no=info[0])

    def tulis(self, teks, kunci="aksi"):
        for baris in bungkus(teks, self.f["konsol"], 392):
            self.konsol.append((baris, WARNA_KONSOL.get(kunci, (230, 233, 239))))
        del self.konsol[:-300]
        self.konsol_scroll = 0

    def beritahu(self, teks):
        self.toast = (teks, 2.4)

    def bicara(self, daftar, ctx=None):
        """Obrolan spontan (gelembung)."""
        self.ob.gelembung(self.pc.susun(daftar, ctx or self.ctx()))

    # ------------------------------------------------------------ misi
    def muat_misi(self, sapa=False, instan=False):
        g = self.game
        self.world.set_level(g.cfg["farm"]["kandang"])
        self.potret()
        self.editor.set_text(g.kode_awal())
        self.view_hud = g.farm.view()
        self.world.set_view(self.view_hud, instan=instan)
        self.uang_tampil = self.view_hud["uang"]
        self.gagal = 0
        if sapa:
            self.konsol = []
            self.terpicu = set()
            self.tulis(t("m_tips"), "info")
            if g.misi_idx == 0 and not g.bebas and not g.tamat:
                self.ob.mulai(self.pc.susun(self.pc.INTRO[min(self.tp["level"], 2)], self.ctx()))
            else:
                self.bicara(self.rng.choice(self.pc.SELAMAT_DATANG))
        else:
            self.bicara(self.rng.choice(self.pc.REAKSI_MISI))

    # ------------------------------------------------------------ obrolan interaktif
    def menu_clue(self):
        if self.sibuk or self.game.tamat or self.ob.aktif():
            return
        g = self.game
        baris = self.pc.susun([(3, "normal", t("m_clue_tanya"))])
        baris[-1]["pilihan"] = [
            (t("m_pil_nayla", n=g.sisa_clue(1)), lambda: self.clue_dari(1)),
            (t("m_pil_letisia", n=g.sisa_clue(2)), lambda: self.clue_dari(2)),
            (t("m_pil_polin", n=g.sisa_clue(3)), lambda: self.clue_dari(3)),
            (t("m_batal"), None)]
        self.ob.mulai(baris)

    def clue_dari(self, h):
        r = self.game.minta_clue(h)
        if r["habis"]:
            self.ob.mulai(self.pc.baris_clue_habis(h, self.rng))
            return
        if r["teks"]:
            self.tulis(f"{NAMA[h]}: {r['teks']}", "info")
            self.ob.mulai(self.pc.baris_clue(h, r["teks"], r["sisa"], self.rng))

    def menu_host(self, h):
        if self.sibuk or self.ob.aktif():
            return
        baris = self.pc.baris_menu_host(h)
        baris[-1]["pilihan"] = [(t("m_pil_clue", n=self.game.sisa_clue(h)), lambda: self.clue_dari(h)),
                                (t("m_pil_ngobrol"), self.ngobrol), (t("m_pil_tidak"), None)]
        self.ob.mulai(baris)

    def ngobrol(self):
        self.ob.mulai(self.pc.susun(self.rng.choice(self.pc.CHAT), self.ctx()))

    def tawarkan_clue(self):
        baris = self.pc.susun(self.pc.TAWARAN_CLUE, dict(n=self.gagal))
        baris[-1]["pilihan"] = [(t("m_pil_minta"), self.menu_clue), (t("m_pil_sendiri"), None)]
        self.ob.mulai(baris)

    def obrolan_acak(self):
        if self.rng.random() < 0.55:
            self.bicara(self.rng.choice(self.pc.CHAT))
        else:
            h, e, tx = self.rng.choice(self.pc.TIPS)
            o = self.rng.choice([x for x in self.pc.REAKSI_TIP if x[0] != h])
            self.bicara([(h, e, tx), o])

    # ------------------------------------------------------------ menjalankan kode
    def jalankan(self):
        if self.sibuk or self.game.tamat or self.dialog or self.ob.aktif():
            return
        self.editor.err = None
        self.konsol = []
        self.tulis(t("m_run"), "info")
        self.res = self.game.jalankan(self.editor.get_text())
        self.antrean = list(self.res["events"])
        self.sibuk, self.fase = True, None

    def update_putar(self, dt):
        dt *= self.kecepatan
        w = self.world
        if self.fase is None:
            if not self.antrean:
                self.selesai()
                return
            self.cur = ev = self.antrean.pop(0)
            if ev["jenis"] == "print":
                self.tulis(ev["teks"], "print")
                self.timer, self.fase = 0.12, "tunggu"
            elif ev["jenis"] in ("info", "warn") or (ev["pos"] is None and ev["jenis"] not in ("jual", "hari", "bonus")):
                self.tulis(ev["teks"], JENIS_KONSOL.get(ev["jenis"], "aksi"))
                self.timer, self.fase = 0.2, "tunggu"
            elif ev["jenis"] in ("hari", "bonus"):
                self._mulai_aksi(ev)
            else:
                w.petani.pergi(w.titik_berdiri(ev))
                self.fase = "jalan"
        elif self.fase == "jalan":
            if w.petani.tiba():
                self._mulai_aksi(self.cur)
        else:
            self.timer -= dt
            if self.timer <= 0:
                self.fase = None

    def _mulai_aksi(self, ev):
        self.world.aksi(ev)
        self.world.set_view(ev["view"])
        self.view_hud = ev["view"]
        self.tulis(ev["teks"], JENIS_KONSOL.get(ev["jenis"], "aksi"))
        self.timer, self.fase = DURASI.get(ev["jenis"], 0.6), "aksi"

    def selesai(self):
        res = self.res
        self.sibuk, self.fase = False, None
        self.world.petani.pergi(RUMAH)
        self.view_hud = res["view"]
        self.world.set_view(res["view"])
        ctx = self.ctx()
        if res["error"]:
            er = res["error"]
            self.gagal += 1
            self.tulis(t("m_err_baris", n=er["baris"], j=self.jenis_tampil(er["jenis"]), p=er["pesan"]), "err")
            if er["kode_baris"]:
                self.tulis(f"   >> {er['kode_baris']}", "err")
            if er["baris"]:
                self.editor.err = er["baris"] - 1
                self.editor.cy, self.editor.cx = er["baris"] - 1, 0
                self.editor._terlihat()
            self.world.teks(430, 270, "Error!", (200, 50, 50))
            if self.gagal % 3 == 0:
                self.tawarkan_clue()
            else:
                skrip = self.rng.choice(self.pc.ERROR.get(er["jenis"], self.pc.ERROR["umum"]))
                self.bicara(skrip, dict(ctx, pesan=er["pesan"], baris=er["baris"]))
        elif res["misi_selesai"]:
            self.gagal = 0
            if res["level_naik"]:
                self._akhir_level(res)
            else:
                self.bicara(self.rng.choice(self.pc.SUKSES), ctx)
                self.muat_misi()
        elif res["goal_gagal"]:
            self.gagal += 1
            self.tulis(res["goal_gagal"], "warn")
            if self.gagal % 3 == 0:
                self.tawarkan_clue()
            else:
                self.bicara(self.rng.choice(self.pc.GAGAL_GOAL), dict(ctx, gagal=res["goal_gagal"]))
        else:
            self.gagal = 0
            self.tulis(t("m_done"), "ok")
            if res["level_naik"]:
                self._akhir_level(res)
            else:
                self._cek_pemicu(res, ctx)

    def _cek_pemicu(self, res, ctx):
        jenis = {e["jenis"] for e in res["events"]}
        v, (_, target) = res["view"], self.tp["cfg"]["impian"]
        calon = []
        if "buruk" in jenis:
            calon.append("layu")
        if any(p["status"] == "siap" for p in v["petak"].values()):
            calon.append("siap")
        f = v["uang"] / target
        for k, b in (("uang75", 0.75), ("uang50", 0.5), ("uang25", 0.25)):
            if f >= b:
                calon.append(k)
                self.terpicu |= {x for x, bb in (("uang75", 0.75), ("uang50", 0.5), ("uang25", 0.25)) if bb < b}
                break
        for j, k in (("bangun", "kandang"), ("jual", "jual"), ("pupuk", "pupuk")):
            if j in jenis:
                calon.append(k)
        for k in calon:
            if k not in self.terpicu:
                self.terpicu.add(k)
                self.bicara(self.pc.PEMICU[k], dict(ctx, uang=rupiah(v["uang"])))
                break

    def _akhir_level(self, res):
        ctx = self.ctx()
        lv = min(self.tp["level"], 2)
        self.ob.mulai(self.pc.susun(self.pc.AKHIR[lv], ctx), selesai=self._tutup_level)

    def _tutup_level(self):
        self.konsol = []
        self.muat_misi(sapa=True, instan=True)

    def mulai_ulang(self):
        if self.sibuk or self.ob.aktif():
            return
        self.dialog = dict(judul=t("m_ulang_judul"), pesan=t("m_ulang_pesan"),
                           host_no=1, ekspresi=self.idx_eks(1, "kaget"),
                           tombol=[(t("m_ya_ulang"), self._ulang_ya), (t("m_batal"), lambda: setattr(self, "dialog", None))])

    def _ulang_ya(self):
        self.dialog = None
        self.game.hapus_progres()
        self.konsol = []
        self.muat_misi(sapa=True, instan=True)

    # ------------------------------------------------------------ tata letak (koordinat logika)
    def rect_tombol(self):
        return dict(run=(10, 470, 150, 36), clue=(168, 470, 126, 36), fungsi=(302, 470, 66, 36), reset=(376, 470, 54, 36),
                    cepat=(1130, 10, 62, 32), ulang=(1200, 10, 68, 32))

    def rect_host(self, h):
        return (448 + (h - 1) * 128, 628, 124, 86)

    def rect_slot(self, i):
        return (846 + i * 80, 636, 76, 76)

    def rect_laci(self):
        return (10, 514, 420, 198)

    def rect_snippet(self, i):
        return (14 + (i % 2) * 208, 520 + (i // 2) * 27, 204, 25)

    # ------------------------------------------------------------ input
    def ke_logika(self, pos):
        return ((pos[0] - self.ofs[0]) / self.skala, (pos[1] - self.ofs[1]) / self.skala)

    def rect_dialog_tombol(self, i):
        n = len(self.dialog["tombol"])
        return (LW // 2 + 250 - (n - i) * 140, LH // 2 + 70, 126, 38)

    def klik(self, p, geser):
        if self.dialog:
            for i, (_, cb) in enumerate(self.dialog["tombol"]):
                if dalam(self.rect_dialog_tombol(i), p):
                    cb()
            return
        if self.ob.klik(p):
            return
        r = self.rect_tombol()
        if dalam(r["run"], p):
            self.jalankan()
        elif dalam(r["clue"], p):
            self.menu_clue()
        elif dalam(r["fungsi"], p):
            self.laci = not self.laci
        elif dalam(r["reset"], p) and not self.sibuk:
            self.editor.set_text(self.game.kode_awal())
        elif dalam(r["cepat"], p):
            self.kecepatan = {1: 2, 2: 3, 3: 1}[self.kecepatan]
        elif dalam(r["ulang"], p):
            self.mulai_ulang()
        elif any(dalam(self.rect_host(h), p) for h in (1, 2, 3)):
            self.menu_host(next(h for h in (1, 2, 3) if dalam(self.rect_host(h), p)))
        elif self.editor.di_dalam(p) and not self.sibuk:
            self.editor.klik(p, geser)
        elif self.laci and dalam(self.rect_laci(), p) and not self.sibuk:
            for i, (kode, _) in enumerate(self.snip):
                if dalam(self.rect_snippet(i), p):
                    self.editor.sisip_baris(kode)
        elif dalam((DUNIA_X, DUNIA_Y, WW, WH), p) and not self.sibuk:
            obj = self.world.cari((p[0] - DUNIA_X, p[1] - DUNIA_Y))
            if obj and obj[0] == "petak":
                self.editor.sisip(str(obj[1]))
                self.beritahu(t("m_toast_petak", n=obj[1]))
            elif obj and obj[0] == "kandang":
                self.editor.sisip(f'"{obj[1]}"')
                self.beritahu(t("m_toast_nama", n=obj[1]))

    def proses_event(self, ev):
        if ev.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self.idle = 0.0
        if ev.type == pygame.QUIT:
            self.jalan = False
        elif ev.type == pygame.VIDEORESIZE:
            try:
                self.layar = pygame.display.set_mode((max(640, ev.w), max(360, ev.h)), pygame.RESIZABLE)
            except Exception:
                pass
        elif ev.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            if ev.key == pygame.K_F11:
                try:
                    pygame.display.toggle_fullscreen()
                except Exception:
                    pass
            elif self.dialog:
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                    self.dialog["tombol"][0][1]()
            elif self.ob.aktif():
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.ob.maju()
                elif ev.key == pygame.K_ESCAPE:
                    self.ob.lewati()
                elif pygame.K_1 <= ev.key <= pygame.K_4:
                    self.ob.pilih(ev.key - pygame.K_1)
            elif ev.key == pygame.K_F5 or (ev.key == pygame.K_RETURN and mods & pygame.KMOD_CTRL):
                self.jalankan()
            elif not self.sibuk:
                self.editor.tombol(ev, mods)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.klik(self.ke_logika(ev.pos), bool(pygame.key.get_mods() & pygame.KMOD_SHIFT))
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            self.editor.lepas()
        elif ev.type == pygame.MOUSEMOTION and ev.buttons[0]:
            self.editor.seret(self.ke_logika(ev.pos))
        elif ev.type == pygame.MOUSEWHEEL:
            p = self.ke_logika(pygame.mouse.get_pos())
            if self.editor.di_dalam(p):
                self.editor.roda(ev.y)
            elif dalam(self.rect_laci(), p) and not self.laci:
                self.konsol_scroll = max(0, min(self.konsol_scroll + ev.y, max(0, len(self.konsol) - 10)))

    # ------------------------------------------------------------ update
    def update(self, dt):
        self.t += dt
        self.ob.update(dt)
        self.world.update(dt * (self.kecepatan if self.sibuk else 1))
        if self.sibuk:
            self.world.petani.kec = 190 * self.kecepatan
            self.update_putar(dt)
        # obrolan spontan saat pemain diam
        if not (self.sibuk or self.ob.aktif() or self.ob.ada_gelembung() or self.dialog or self.game.tamat):
            self.idle += dt
            if self.idle > self.idle_batas:
                self.idle, self.idle_batas = 0.0, self.rng.uniform(40, 70)
                self.obrolan_acak()
        # ekspresi kembali normal setelah obrolan selesai
        if self.ob.aktif() or self.ob.ada_gelembung():
            self.eks_diam = 0.0
        else:
            self.eks_diam += dt
            if self.eks_diam > 2.5:
                self.eks = {1: "normal", 2: "normal", 3: "normal"}
        for w, y, kecil in self.world.koin_keluar:
            for i in range(10):
                self.koin.append(dict(t=-i * 0.06, x0=DUNIA_X + w + (i - 5) * 4, y0=DUNIA_Y + y))
        self.world.koin_keluar = []
        for c in self.koin:
            c["t"] += dt * 1.1
        self.koin = [c for c in self.koin if c["t"] < 1.0]
        self.uang_tampil += (self.view_hud["uang"] - self.uang_tampil) * min(1.0, dt * 5)
        if abs(self.view_hud["uang"] - self.uang_tampil) < 1:
            self.uang_tampil = self.view_hud["uang"]
        self.toast = (self.toast[0], max(0.0, self.toast[1] - dt))
        p = self.ke_logika(pygame.mouse.get_pos())
        self.world.sorot, self.tip = None, None
        if self.dialog or self.ob.aktif():
            return
        if dalam((DUNIA_X, DUNIA_Y, WW, WH), p):
            obj = self.world.cari((p[0] - DUNIA_X, p[1] - DUNIA_Y))
            if obj:
                self.world.sorot = self.world.rect_objek(obj)
                self.tip = self.world.keterangan(obj)
        for i in range(5):
            if dalam(self.rect_slot(i), p):
                self.tip = self.tip_inventori(i)
        for h in (1, 2, 3):
            if dalam(self.rect_host(h), p):
                self.tip = [NAMA[h], t("m_tip_host")]

    def tip_inventori(self, i):
        v = self.view_hud
        if i == 3:
            stok = [f"{nm(k)}: {n}" for k, n in v["stok"].items() if n > 0]
            return [t("m_inv_panen")] + (stok or [t("m_inv_kosong")])
        return [t(["m_inv_benih", "m_inv_pupuk", "m_inv_air", "", "m_inv_pakan"][i])]

    def jenis_tampil(self, jenis):
        return {"Aturan Game": t("m_j_game"), "Kosong": t("m_j_kosong")}.get(jenis, jenis)

    # ------------------------------------------------------------ gambar
    def teks(self, s, kunci, isi, warna, pos, anchor="tl"):
        im = self.f[kunci].render(isi, True, warna)
        x, y = pos
        if anchor == "c":
            x, y = x - im.get_width() / 2, y - im.get_height() / 2
        s.blit(im, (x, y))

    def tombol(self, s, rect, label, warna, aktif=True, ukuran="tebal", fg=(255, 255, 255)):
        p = self.ke_logika(pygame.mouse.get_pos())
        hover = dalam(rect, p) and aktif and not self.dialog
        w = tuple(min(255, c + 25) for c in warna) if hover else warna
        if not aktif:
            w = (90, 96, 108)
        pygame.draw.rect(s, (0, 0, 0), (rect[0], rect[1] + 3, rect[2], rect[3]), border_radius=9)
        pygame.draw.rect(s, w, (rect[0], rect[1] + (2 if hover else 0), rect[2], rect[3]), border_radius=9)
        self.teks(s, ukuran, label, fg, (rect[0] + rect[2] / 2, rect[1] + rect[3] / 2 + (2 if hover else 0)), "c")

    def gambar_atas(self, s):
        tp = self.tp
        cfg = tp["cfg"]
        pygame.draw.rect(s, COKELAT_TUA, (0, 0, LW, ATAS))
        pygame.draw.rect(s, (47, 29, 15), (0, ATAS - 4, LW, 4))
        self.teks(s, "logo", "Code Farm", EMAS, (16, 8))
        pygame.draw.rect(s, (107, 143, 47), (176, 12, 262, 26), border_radius=13)
        self.teks(s, "tebal", f"LEVEL {tp['level'] + 1} / {len(self.game.levels)}  \u00b7  {cfg['nama']}", (255, 255, 255), (307, 25), "c")
        nama, target = cfg["impian"]
        self.teks(s, "kecil", t("m_impian", p=NAMA[cfg["pemilik"]], n=nama, a=rupiah(self.uang_tampil), b=rupiah(target)), KREM, (452, 6))
        pygame.draw.rect(s, (47, 29, 15), (452, 25, 430, 14), border_radius=7)
        isi = int(430 * max(0.0, min(1.0, self.uang_tampil / target)))
        if isi > 6:
            pygame.draw.rect(s, EMAS, (452, 25, isi, 14), border_radius=7)
        pygame.draw.circle(s, EMAS, (908, 26), 11)
        pygame.draw.circle(s, (200, 154, 30), (908, 26), 11, 3)
        self.teks(s, "judul", rupiah(self.uang_tampil).replace("Rp ", ""), KREM, (926, 16))
        pygame.draw.circle(s, (255, 214, 80), (1050, 26), 9)
        for k in range(8):
            a = k * math.pi / 4 + self.t
            pygame.draw.line(s, (255, 214, 80), (1050 + 12 * math.cos(a), 26 + 12 * math.sin(a)), (1050 + 16 * math.cos(a), 26 + 16 * math.sin(a)), 2)
        self.teks(s, "judul", t("m_hari", n=self.view_hud["hari"]), KREM, (1072, 16))
        r = self.rect_tombol()
        self.tombol(s, r["cepat"], f"x{self.kecepatan}", (60, 90, 140), ukuran="tebal")
        self.tombol(s, r["ulang"], t("m_btn_ulang"), (46, 52, 68), ukuran="kecil")

    def gambar_kiri(self, s):
        g, tp = self.game, self.tp
        pygame.draw.rect(s, PANEL, (0, ATAS, KIRI, LH - ATAS))
        pygame.draw.rect(s, (47, 29, 15), (KIRI - 4, ATAS, 4, LH - ATAS))
        for i, nama in enumerate(t("m_modes").split("|")):
            aktif = i == tp["mode"]
            r = (10 + i * 140, 58, 134, 28)
            pygame.draw.rect(s, (107, 143, 47) if aktif else (44, 52, 68), r, border_radius=8)
            self.teks(s, "kecil", nama, (255, 255, 255) if aktif else (143, 155, 179), (r[0] + 67, r[1] + 14), "c")
        no, total, judul, uraian = tp["info"]
        pygame.draw.rect(s, (44, 52, 68), (10, 92, 420, 68), border_radius=8)
        self.teks(s, "judul", (t("m_misi_judul", a=no, b=total, j=judul) if not tp["bebas"] and not tp["tamat"] else judul), EMAS, (20, 97))
        for i, baris in enumerate(bungkus(uraian, self.f["sedang"], 400)[:3]):
            self.teks(s, "sedang", baris, (230, 233, 239), (20, 118 + i * 14))
        self.editor.gambar(s, self.dt)
        r = self.rect_tombol()
        libur = self.sibuk or self.ob.aktif()
        self.tombol(s, r["run"], t("m_btn_run"), HIJAU, not libur, "judul")
        self.tombol(s, r["clue"], t("m_btn_clue"), EMAS, not libur, "tebal", COKELAT_TUA)
        self.tombol(s, r["fungsi"], t("m_btn_fungsi"), (130, 90, 200) if self.laci else (60, 90, 140))
        self.tombol(s, r["reset"], t("m_btn_reset"), (60, 68, 88), not libur, "kecil")
        kr = self.rect_laci()
        pygame.draw.rect(s, (13, 17, 23), kr, border_radius=8)
        if self.laci:
            p = self.ke_logika(pygame.mouse.get_pos())
            for i, (kode, ket) in enumerate(self.snip):
                rr = self.rect_snippet(i)
                pygame.draw.rect(s, (60, 80, 120) if dalam(rr, p) else (36, 44, 60), rr, border_radius=6)
                self.teks(s, "kecil2", ket, EMAS, (rr[0] + 8, rr[1] + 6))
            self.teks(s, "kecil2", t("m_laci"), (143, 155, 179), (kr[0] + 8, kr[1] + kr[3] - 16))
        else:
            baris = self.konsol[max(0, len(self.konsol) - 10 - self.konsol_scroll):len(self.konsol) - self.konsol_scroll]
            for i, (isi, warna) in enumerate(baris):
                s.blit(self.f["konsol"].render(isi, True, warna), (kr[0] + 10, kr[1] + 8 + i * 18))

    def gambar_bawah(self, s):
        p = self.ke_logika(pygame.mouse.get_pos())
        bicara = self.ob.penutur()
        pygame.draw.rect(s, (60, 38, 20), (DUNIA_X, 622, WW, LH - 622))
        for h in (1, 2, 3):
            r = self.rect_host(h)
            aktif = bicara == h
            hover = dalam(r, p) and not self.ob.aktif() and not self.dialog
            warna = WARNA[h]
            pygame.draw.rect(s, (47, 29, 15), (r[0] - 3, r[1] - 3, r[2] + 6, r[3] + 6), border_radius=14)
            pygame.draw.rect(s, KREM, r, border_radius=12)
            pygame.draw.rect(s, EMAS if (aktif or hover) else warna, r, 4 if aktif else 3, border_radius=12)
            lompat = math.sin(self.t * 9) * 3 if aktif else math.sin(self.t * 2 + h) * 1.5
            s.blit(self.aset.host(h, self.idx_eks(h, self.eks[h]), 108), (r[0] + 8, r[1] - 22 + lompat))
            pygame.draw.rect(s, warna, (r[0] + 3, r[1] + 62, r[2] - 6, 21), border_radius=8)
            self.teks(s, "kecil2", NAMA[h], (255, 255, 255), (r[0] + 10, r[1] + 66))
            sisa = self.game.sisa_clue(h)
            for j in range(3):
                pygame.draw.circle(s, EMAS if j < sisa else (110, 90, 80), (r[0] + 86 + j * 11, r[1] + 73), 4)
        v = self.view_hud
        petak = v["petak"].values()
        angka = [sum(1 for x in petak if x["status"] == "tumbuh"), sum(1 for x in petak if x["pupuk"]),
                 sum(1 for x in petak if x["siram"]), sum(v["stok"].values()),
                 sum(1 for k in v["kandang"].values() if k["kenyang"])]
        for i, nama in enumerate(t("m_ikon").split("|")):
            r = self.rect_slot(i)
            pygame.draw.rect(s, (47, 29, 15), (r[0] - 3, r[1] - 3, r[2] + 6, r[3] + 6), border_radius=14)
            pygame.draw.rect(s, KREM, r, border_radius=12)
            pygame.draw.rect(s, COKELAT, r, 3, border_radius=12)
            s.blit(self.aset.ikon(i, 48), (r[0] + 14, r[1] + 5))
            self.teks(s, "kecil", nama, COKELAT_TUA, (r[0] + r[2] / 2, r[1] + 62), "c")
            pygame.draw.circle(s, (198, 40, 40), (r[0] + r[2] - 10, r[1] + 10), 11)
            self.teks(s, "kecil", str(angka[i]), (255, 255, 255), (r[0] + r[2] - 10, r[1] + 10), "c")

    def gambar_tip(self, s):
        if not self.tip:
            return
        p = self.ke_logika(pygame.mouse.get_pos())
        lebar = max(self.f["sedang"].size(b)[0] for b in self.tip) + 20
        tinggi = len(self.tip) * 18 + 14
        x, y = min(p[0] + 16, LW - lebar - 6), min(p[1] + 16, LH - tinggi - 6)
        pygame.draw.rect(s, (0, 0, 0), (x + 3, y + 3, lebar, tinggi), border_radius=8)
        pygame.draw.rect(s, (40, 28, 18), (x, y, lebar, tinggi), border_radius=8)
        pygame.draw.rect(s, EMAS, (x, y, lebar, tinggi), 2, border_radius=8)
        for i, b in enumerate(self.tip):
            self.teks(s, "tebal" if i == 0 else "sedang", b, EMAS if i == 0 else (240, 230, 210), (x + 10, y + 7 + i * 18))

    def gambar_dialog(self, s):
        d = self.dialog
        gelap = pygame.Surface((LW, LH), pygame.SRCALPHA)
        gelap.fill((0, 0, 0, 150))
        s.blit(gelap, (0, 0))
        r = (LW // 2 - 280, LH // 2 - 130, 560, 260)
        pygame.draw.rect(s, KREM, r, border_radius=18)
        pygame.draw.rect(s, COKELAT, r, 5, border_radius=18)
        s.blit(self.aset.host(max(1, d["host_no"]), d["ekspresi"], 150), (r[0] + 14, r[1] + 20))
        self.teks(s, "besar", d["judul"], COKELAT_TUA, (r[0] + 180, r[1] + 26))
        for i, b in enumerate(bungkus(d["pesan"], self.f["sedang"], 350)):
            self.teks(s, "sedang", b, COKELAT_TUA, (r[0] + 180, r[1] + 66 + i * 18))
        for i, (label, _) in enumerate(d["tombol"]):
            self.tombol(s, self.rect_dialog_tombol(i), label, HIJAU if i == 0 else (130, 130, 130), True, "judul")

    def _tampilkan(self):
        """Menampilkan layar logika ke jendela (diskalakan dan dipusatkan)."""
        s = self.v
        w, h = self.layar.get_size()
        self.skala = min(w / LW, h / LH)
        nw, nh = int(LW * self.skala), int(LH * self.skala)
        self.ofs = ((w - nw) // 2, (h - nh) // 2)
        self.layar.fill((0, 0, 0))
        if (nw, nh) == (LW, LH):
            self.layar.blit(s, self.ofs)
        else:
            self.layar.blit(pygame.transform.smoothscale(s, (nw, nh)), self.ofs)
        pygame.display.flip()

    def pilih_bahasa(self):
        """Layar pertama: pemain memilih Bahasa Indonesia atau English."""
        berkas = os.path.join(BASE, "bahasa.json")
        pilih = 0
        try:
            with open(berkas, encoding="utf-8") as f:
                pilih = 1 if json.load(f).get("lang") == "en" else 0
        except (OSError, ValueError):
            pass
        kartu = [(320, 290, 300, 230), (660, 290, 300, 230)]
        info = [("ID", "Bahasa Indonesia", "Main dalam bahasa Indonesia", "id", "1"),
                ("EN", "English", "Play in English", "en", "2")]
        waktu = 0.0
        while self.jalan:
            dt = min(0.05, self.jam.tick(60) / 1000.0)
            waktu += dt
            hasil = None
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    self.jalan = False
                elif ev.type == pygame.VIDEORESIZE:
                    try:
                        self.layar = pygame.display.set_mode((max(640, ev.w), max(360, ev.h)), pygame.RESIZABLE)
                    except Exception:
                        pass
                elif ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_1:
                        hasil = 0
                    elif ev.key == pygame.K_2:
                        hasil = 1
                    elif ev.key == pygame.K_LEFT:
                        pilih = 0
                    elif ev.key == pygame.K_RIGHT:
                        pilih = 1
                    elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        hasil = pilih
                    elif ev.key == pygame.K_F11:
                        try:
                            pygame.display.toggle_fullscreen()
                        except Exception:
                            pass
                elif ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                    p = self.ke_logika(ev.pos)
                    for i, r in enumerate(kartu):
                        if dalam(r, p):
                            pilih = i
                            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                                hasil = i
            s = self.v
            s.fill((74, 47, 26))
            pygame.draw.rect(s, (60, 38, 20), (0, 560, LW, 160))
            self.teks(s, "raksasa", "Code Farm", EMAS, (LW / 2, 130), "c")
            self.teks(s, "besar", "Pilih bahasa  /  Choose your language", KREM, (LW / 2, 215), "c")
            for i, ((x, y, w, h), (kode, nama, ket, _, tombol)) in enumerate(zip(kartu, info)):
                aktif = i == pilih
                naik = -8 if aktif else 0
                pygame.draw.rect(s, (30, 18, 8), (x + 4, y + naik + 8, w, h), border_radius=22)
                pygame.draw.rect(s, KREM, (x, y + naik, w, h), border_radius=22)
                pygame.draw.rect(s, EMAS if aktif else COKELAT, (x, y + naik, w, h), 6 if aktif else 4, border_radius=22)
                pygame.draw.circle(s, (107, 143, 47) if i == 0 else (64, 104, 178), (x + w // 2, y + naik + 78), 46)
                self.teks(s, "raksasa", kode, (255, 255, 255), (x + w // 2, y + naik + 78), "c")
                self.teks(s, "besar", nama, COKELAT_TUA, (x + w // 2, y + naik + 154), "c")
                self.teks(s, "sedang", ket, COKELAT_TUA, (x + w // 2, y + naik + 190), "c")
                self.teks(s, "kecil", tombol, COKELAT, (x + 20, y + naik + 16))
            for i, (nama, x) in enumerate([("carrot", 120), ("cow", 330), ("hen_brown", 640), ("pumpkin", 930), ("sheep", 1130)]):
                sp = self.aset.sprite(nama, 3)
                s.blit(sp, (x - sp.get_width() / 2, 700 - sp.get_height() + math.sin(waktu * 3 + i) * 5))
            self.teks(s, "sedang", "\u2190 \u2192  Enter   \u00b7   1 / 2   \u00b7   click", (190, 175, 150), (LW / 2, 548), "c")
            self._tampilkan()
            if hasil is not None:
                set_lang(info[hasil][3])
                try:
                    with open(berkas, "w", encoding="utf-8") as f:
                        json.dump({"lang": info[hasil][3]}, f)
                except OSError:
                    pass
                return
        pygame.quit()
        raise SystemExit

    def gambar(self):
        s = self.v
        s.fill((0, 0, 0))
        s.blit(self.world.gambar(), (DUNIA_X, DUNIA_Y))
        self.gambar_atas(s)
        self.gambar_kiri(s)
        self.gambar_bawah(s)
        for c in self.koin:                       # koin terbang menuju penghitung uang
            if c["t"] < 0:
                continue
            k = c["t"]
            x = c["x0"] + (908 - c["x0"]) * k
            y = c["y0"] + (26 - c["y0"]) * k - math.sin(k * math.pi) * 90
            pygame.draw.circle(s, EMAS, (int(x), int(y)), 7)
            pygame.draw.circle(s, (200, 154, 30), (int(x), int(y)), 7, 2)
        self.ob.gambar(s)
        self.gambar_tip(s)
        if self.toast[1] > 0:
            im = self.f["tebal"].render(self.toast[0], True, (255, 255, 255))
            r = (LW // 2 + 110 - im.get_width() // 2 - 14, LH - 190, im.get_width() + 28, 34)
            pygame.draw.rect(s, (30, 30, 40), r, border_radius=17)
            s.blit(im, (r[0] + 14, r[1] + 8))
        if self.dialog:
            self.gambar_dialog(s)
        self._tampilkan()

    def run(self):
        while self.jalan:
            self.dt = min(0.05, self.jam.tick(60) / 1000.0)
            for ev in pygame.event.get():
                self.proses_event(ev)
            self.update(self.dt)
            self.gambar()
        pygame.quit()


if __name__ == "__main__":
    App().run()
