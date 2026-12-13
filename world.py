"""world.py - Dunia kebun: peta, tanaman tumbuh, hewan berjalan, petani, dan efek animasi."""
import math
import random

import pygame

from assets import SPRITE_HEWAN, SPRITE_TANAMAN
from bahasa import nm, t
from engine import HARGA_JUAL, TANAMAN, TERNAK, rupiah

WW, WH = 840, 668
PETAK_X0, PETAK_Y0, PLOT_W, PLOT_H, GAP = 285, 345, 66, 96, 6
KANDANG = {"sapi": (14, 134, 278, 272), "domba": (296, 134, 560, 272), "ayam": (578, 134, 826, 272)}
KANDANG_LEVEL = {"sapi": 2, "domba": 2, "ayam": 3}
PASAR_KAKI = (150, 536)
PASAR_RECT = (104, 444, 196, 536)
RUMAH = (430, 312)

# (sprite, x tengah, y kaki, skala)
DEKOR_ATAS = [("silo_stone", 50, 124, 1.5), ("barn_red2", 140, 124, 1.5), ("barn_green", 232, 118, 1.5),
              ("windmill", 316, 128, 1.5), ("tower_red", 398, 128, 1.4), ("tree_apple", 478, 122, 1.4),
              ("tree_orange", 546, 118, 1.4), ("tree_lemon", 614, 122, 1.4), ("tree_pear", 682, 118, 1.4),
              ("tree_plum", 746, 122, 1.4), ("bigtree", 806, 124, 1.3)]
DEKOR_BAWAH = [("well", 62, 436, 1.4), ("stall_red", 150, 536, 1.4), ("f_yellow", 38, 520, 1.2),
               ("f_pink", 236, 560, 1.2), ("f_blue", 250, 340, 1.0), ("scarecrow", 584, 452, 1.4),
               ("bush_tree", 640, 380, 1.5), ("barrel", 706, 420, 1.3), ("wheelbarrow", 770, 500, 1.3),
               ("crate", 690, 520, 1.3), ("mushroom", 626, 560, 1.2), ("logs", 790, 400, 1.2),
               ("rocks", 610, 506, 1.2), ("sunflower", 24, 330, 1.2), ("f_red", 100, 350, 1.0)]


def rect_petak(n):
    col, row = (n - 1) % 4, (n - 1) // 4
    return (PETAK_X0 + col * (PLOT_W + GAP), PETAK_Y0 + row * (PLOT_H + GAP), PLOT_W, PLOT_H)


def dalam(r, p):
    return r[0] <= p[0] < r[0] + r[2] and r[1] <= p[1] < r[1] + r[3]


def buram(surf, warna_alpha, rect, radius=0):
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    pygame.draw.rect(s, warna_alpha, (0, 0, rect[2], rect[3]), border_radius=radius)
    surf.blit(s, (rect[0], rect[1]))


class Hewan:
    def __init__(self, jenis, sprite, area, skala):
        self.jenis, self.sprite, self.skala = jenis, sprite, skala
        self.x = random.uniform(area[0] + 24, area[2] - 24)
        self.y = random.uniform(area[1] + 70, area[3] - 14)
        self.tx, self.ty = self.x, self.y
        self.kec = random.uniform(24, 38) * (1.6 if jenis == "ayam" else 1.0)
        self.jalan = False
        self.timer = random.uniform(0.3, 2.5)
        self.hadap = random.choice([-1, 1])
        self.t = random.uniform(0, 6)
        self.muncul = 0.0
        self.makan = 0.0

    def update(self, dt, area):
        self.t += dt
        self.muncul = min(1.0, self.muncul + dt * 2.5)
        self.makan = max(0.0, self.makan - dt)
        if self.makan > 0:
            return
        if not self.jalan:
            self.timer -= dt
            if self.timer <= 0:
                self.tx = random.uniform(area[0] + 24, area[2] - 24)
                self.ty = random.uniform(area[1] + 70, area[3] - 14)
                self.jalan = True
        else:
            dx, dy = self.tx - self.x, self.ty - self.y
            d = math.hypot(dx, dy)
            if d < 2:
                self.jalan, self.timer = False, random.uniform(1.0, 4.0)
            else:
                langkah = min(d, self.kec * dt)
                self.x += dx / d * langkah
                self.y += dy / d * langkah
                if abs(dx) > 1:
                    self.hadap = 1 if dx > 0 else -1

    def gambar(self, s, aset):
        sp = aset.sprite(self.sprite, self.skala, flip=self.hadap < 0)
        w, h = sp.get_size()
        lompat = abs(math.sin(self.t * (9 if self.jenis == "ayam" else 6))) * (3 if self.jalan else 0)
        napas = math.sin(self.t * 2 + self.x) * 0.02
        if self.makan > 0:                                   # menunduk saat makan
            lompat = -abs(math.sin(self.t * 10)) * 3
            napas = -0.06
        if self.muncul < 1.0:
            k = max(0.05, self.muncul)
            sp = pygame.transform.scale(sp, (max(1, int(w * k)), max(1, int(h * k))))
            w, h = sp.get_size()
        elif abs(napas) > 0.001:
            sp = pygame.transform.scale(sp, (w, max(1, int(h * (1 + napas)))))
            h = sp.get_height()
        pygame.draw.ellipse(s, (30, 60, 20), (self.x - w * 0.4, self.y - 4, w * 0.8, 8))
        s.blit(sp, (self.x - w / 2, self.y - h - lompat))


class Petani:
    def __init__(self):
        self.x, self.y = RUMAH
        self.tx, self.ty = RUMAH
        self.hadap, self.t, self.aksi = 1, 0.0, 0.0
        self.kec = 190.0

    def pergi(self, p):
        self.tx, self.ty = p

    def tiba(self):
        return math.hypot(self.tx - self.x, self.ty - self.y) < 3

    def update(self, dt):
        self.aksi = max(0.0, self.aksi - dt)
        dx, dy = self.tx - self.x, self.ty - self.y
        d = math.hypot(dx, dy)
        if d > 1:
            langkah = min(d, self.kec * dt)
            self.x += dx / d * langkah
            self.y += dy / d * langkah
            if abs(dx) > 1:
                self.hadap = 1 if dx > 0 else -1
            self.t += dt * 12
        else:
            self.t += dt * 3

    def gambar(self, s, aset):
        sp = aset.sprite("farmer", 0.72, flip=self.hadap < 0)
        w, h = sp.get_size()
        jalan = math.hypot(self.tx - self.x, self.ty - self.y) > 1
        lompat = abs(math.sin(self.t)) * 4 if jalan else 0
        if self.aksi > 0:                                    # gerak membungkuk saat bekerja
            lompat = -abs(math.sin(self.aksi * 14)) * 5
            sp = pygame.transform.scale(sp, (w, int(h * (0.93 + 0.07 * math.cos(self.aksi * 14)))))
            h = sp.get_height()
        pygame.draw.ellipse(s, (30, 60, 20), (self.x - w * 0.38, self.y - 5, w * 0.76, 10))
        s.blit(sp, (self.x - w / 2, self.y - h - lompat))


class World:
    def __init__(self, aset, fonts):
        self.aset, self.f = aset, fonts
        self.rng = random.Random(11)
        self.view = None
        self.level_kandang = []
        self.t = 0.0
        self.prog, self.status_lama = {}, {}
        self.hewan = {j: [] for j in KANDANG}
        self.petani = Petani()
        self.partikel = []
        self.koin_keluar = []              # (x_layar_dunia, y, jumlah) -> diurus App
        self.malam = 0.0
        self.bangun_t = {}
        self.sorot = None
        self.surf = pygame.Surface((WW, WH))
        self.bg, self.depan = self._buat_latar()

    # ------------------------------------------------------------ latar statis
    def _buat_latar(self):
        a, rng = self.aset, self.rng
        bg = pygame.Surface((WW, WH))
        tiles = [a.sprite("grass", 2), a.sprite("grass2", 2)]
        for ty in range(0, WH, 40):
            for tx in range(0, WW, 40):
                bg.blit(tiles[rng.randint(0, 1)], (tx, ty))
        # jalan tanah
        dirt = a.sprite("dirt", 2)
        for tx in range(0, WW, dirt.get_width()):
            bg.blit(dirt, (tx, 286))
        pygame.draw.line(bg, (170, 118, 60), (0, 286), (WW, 286), 3)
        pygame.draw.line(bg, (170, 118, 60), (0, 325), (WW, 325), 3)
        # bunga-bunga kecil di rumput
        zona_bebas = [(0, 330, 270, 238), (560, 330, 280, 238)]
        for _ in range(26):
            z = rng.choice(zona_bebas)
            sp = a.sprite(rng.choice(["f_yellow", "f_pink", "f_blue"]), 0.55)
            bg.blit(sp, (z[0] + rng.randint(0, z[2]), z[1] + rng.randint(0, z[3])))
        # kandang: lantai, palung, jerami, pagar belakang
        depan = pygame.Surface((WW, WH), pygame.SRCALPHA)
        for jenis, ar in KANDANG.items():
            buram(bg, (150, 112, 62, 95), (ar[0], ar[1] + 26, ar[2] - ar[0], ar[3] - ar[1] - 26), 6)
            bg.blit(a.sprite("trough", 1.0), (ar[2] - 50, ar[1] + 38))
            bg.blit(a.sprite("hay", 1.1), (ar[0] + 8, ar[1] + 34))
            pagar = a.sprite("fence", 1.2)
            fw = pagar.get_width() - 2
            for x in range(ar[0], ar[2] - fw // 2, fw):
                bg.blit(pagar, (x, ar[1] + 4))
                depan.blit(pagar, (x, ar[3] - pagar.get_height()))
            for x in (ar[0] - 2, ar[2] - 6):
                pygame.draw.rect(bg, (122, 78, 38), (x, ar[1] + 14, 8, ar[3] - ar[1] - 12), border_radius=3)
                pygame.draw.rect(bg, (84, 52, 24), (x + 5, ar[1] + 14, 3, ar[3] - ar[1] - 12))
        for sprite, x, y, sk in sorted(DEKOR_ATAS + DEKOR_BAWAH, key=lambda d: d[2]):
            sp = a.sprite(sprite, sk)
            pygame.draw.ellipse(bg, (40, 75, 25), (x - sp.get_width() * 0.42, y - 6, sp.get_width() * 0.84, 12))
            bg.blit(sp, (x - sp.get_width() / 2, y - sp.get_height()))
        return bg, depan

    # ------------------------------------------------------------ keadaan
    def set_level(self, kandang_ok):
        self.level_kandang = list(kandang_ok)

    def set_view(self, view, instan=False):
        lama = self.view
        self.view = view
        for n, info in view["petak"].items():
            st, st0 = info["status"], self.status_lama.get(n)
            target = 1.0 if info["status"] == "siap" else (info["umur"] / max(1, info["hari_tumbuh"]) if info["tanaman"] else 0.0)
            if instan or n not in self.prog:
                self.prog[n] = target
            elif st == "tumbuh" and st0 in (None, "kosong", "layu", "siap") and info["umur"] == 0:
                self.prog[n] = 0.0
            if st0 and st != st0 and not instan:
                x, y, w, h = rect_petak(n)
                if st == "siap":
                    self.bintang(x + w / 2, y + h / 2, 10)
                elif st == "layu":
                    self.asap(x + w / 2, y + h / 2)
            self.status_lama[n] = st
        for jenis, ar in KANDANG.items():
            k = view["kandang"].get(jenis)
            ada = self.hewan[jenis]
            butuh = k["jumlah"] if k else 0
            while len(ada) < butuh:
                nama = SPRITE_HEWAN[jenis][len(ada) % len(SPRITE_HEWAN[jenis])]
                h = Hewan(jenis, nama, ar, {"sapi": 1.15, "domba": 1.2, "ayam": 1.3}[jenis])
                h.muncul = 1.0 if instan else 0.0
                ada.append(h)
            del ada[butuh:]

    # ------------------------------------------------------------ efek
    def titik(self, x, y, warna, n=10, sebar=40, naik=60, grav=120, hidup=0.7, r=3):
        for _ in range(n):
            self.partikel.append(dict(k="titik", x=x, y=y, vx=random.uniform(-sebar, sebar),
                                      vy=-random.uniform(naik * 0.3, naik), g=grav, life=hidup * random.uniform(0.7, 1.2),
                                      max=hidup, w=warna, r=r))

    def bintang(self, x, y, n=8):
        for _ in range(n):
            self.partikel.append(dict(k="bintang", x=x + random.uniform(-26, 26), y=y + random.uniform(-30, 20),
                                      vx=0, vy=-random.uniform(10, 30), g=0, life=random.uniform(0.6, 1.1), max=1.1,
                                      w=(255, 235, 120), r=random.uniform(4, 8)))

    def asap(self, x, y):
        self.titik(x, y, (120, 120, 120), 12, 20, 40, -20, 1.0, 6)

    def tetes(self, x, y):
        for i in range(14):
            self.partikel.append(dict(k="tetes", x=x + random.uniform(-26, 26), y=y - 60 - random.uniform(0, 30),
                                      vx=0, vy=random.uniform(160, 240), g=0, life=0.45 + i * 0.02, max=0.8,
                                      w=(90, 170, 235), r=2))

    def teks(self, x, y, s, warna):
        self.partikel.append(dict(k="teks", x=x, y=y, vx=0, vy=-34, g=0, life=1.3, max=1.3, w=warna, s=s, r=0))

    def hati(self, x, y):
        self.partikel.append(dict(k="hati", x=x, y=y, vx=random.uniform(-10, 10), vy=-38, g=0, life=1.1, max=1.1,
                                  w=(240, 90, 120), r=6))

    def pusat_target(self, pos):
        if pos is None:
            return PASAR_KAKI[0], PASAR_KAKI[1] - 50
        if pos[0] == "petak":
            x, y, w, h = rect_petak(pos[1])
            return x + w / 2, y + h / 2
        ar = KANDANG[pos[1]]
        return (ar[0] + ar[2]) / 2, (ar[1] + ar[3]) / 2

    def titik_berdiri(self, ev):
        pos = ev["pos"]
        if ev["jenis"] == "jual" or pos is None:
            return PASAR_KAKI[0], PASAR_KAKI[1] + 16
        if pos[0] == "petak":
            x, y, w, h = rect_petak(pos[1])
            return x + w / 2, y + h + 20
        ar = KANDANG[pos[1]]
        return (ar[0] + ar[2]) / 2, ar[3] + 22

    def aksi(self, ev):
        """Memulai efek animasi untuk satu kejadian game."""
        j, pos = ev["jenis"], ev["pos"]
        cx, cy = self.pusat_target(pos)
        if j in ("bonus", "hari"):
            cx, cy = WW / 2, 300
        self.petani.aksi = 0.7
        if j == "buka":
            self.titik(cx, cy + 20, (150, 110, 60), 16, 55, 50, 140, 0.7, 4)
        elif j == "tanam":
            self.titik(cx, cy, (110, 190, 80), 10, 30, 50, 120, 0.7, 3)
            self.prog[pos[1]] = 0.0
        elif j == "siram":
            self.tetes(cx, cy)
        elif j == "pupuk":
            self.titik(cx, cy + 10, (200, 220, 90), 12, 35, 70, -10, 0.9, 3)
        elif j == "panen":
            self.bintang(cx, cy, 10)
            if pos[0] == "petak":
                self.petani.aksi = 0.8
        elif j == "makan" and pos:
            for h in self.hewan.get(pos[1], []):
                h.makan = 1.4
                self.hati(h.x, h.y - 40)
            self.titik(cx, cy, (210, 180, 90), 12, 60, 30, 100, 0.8, 3)
        elif j == "bangun" and pos:
            self.titik(cx, cy + 30, (190, 160, 110), 24, 90, 60, 140, 0.9, 5)
            self.bangun_t[pos[1]] = 0.0
        elif j == "jual":
            self.koin_keluar.append((PASAR_KAKI[0], PASAR_KAKI[1] - 70, ev["kecil"]))
            self.titik(PASAR_KAKI[0], PASAR_KAKI[1] - 60, (255, 215, 60), 14, 50, 70, 120, 0.8, 4)
        elif j == "hari":
            self.malam = 1.0
        elif j == "bonus":
            self.bintang(WW / 2, 320, 18)
        elif j == "buruk" and pos:
            self.asap(cx, cy)
        if ev["kecil"] and j != "jual":
            warna = (40, 130, 50) if ev["kecil"].startswith("+") else (200, 50, 50) if ev["kecil"].startswith("-") or "layu" in ev["kecil"] else (30, 100, 190)
            self.teks(cx, cy - 36, ev["kecil"], warna)

    # ------------------------------------------------------------ update
    def update(self, dt):
        self.t += dt
        self.petani.update(dt)
        for jenis, daftar in self.hewan.items():
            for h in daftar:
                h.update(dt, KANDANG[jenis])
        for n in self.prog:
            info = self.view["petak"][n] if self.view else None
            if info:
                target = 1.0 if info["status"] == "siap" else (info["umur"] / max(1, info["hari_tumbuh"]) if info["tanaman"] else 0.0)
                self.prog[n] += (target - self.prog[n]) * min(1.0, dt * 3.0)
        self.malam = max(0.0, self.malam - dt * 0.9)
        for j in list(self.bangun_t):
            self.bangun_t[j] += dt
            if self.bangun_t[j] > 1.0:
                del self.bangun_t[j]
        for p in self.partikel:
            p["life"] -= dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += p["g"] * dt
        self.partikel = [p for p in self.partikel if p["life"] > 0]

    # ------------------------------------------------------------ gambar
    def _tag(self, s, teks, cx, cy, bg=(74, 47, 26), fg=(255, 233, 168)):
        im = self.f["kecil"].render(teks, True, fg)
        r = (int(cx - im.get_width() / 2 - 6), int(cy - im.get_height() / 2 - 2), im.get_width() + 12, im.get_height() + 4)
        pygame.draw.rect(s, bg, r, border_radius=6)
        s.blit(im, (r[0] + 6, r[1] + 2))

    def _petak(self, s, n, info):
        a, t = self.aset, self.t
        x, y, w, h = rect_petak(n)
        st = info["status"]
        if not info["tersedia"]:
            buram(s, (20, 14, 8, 150), (x - 3, y - 3, w + 6, h + 6), 6)
            self._gembok(s, x + w // 2, y + h // 2 - 8)
            self._tag(s, f"Lv {info['level']}", x + w / 2, y + h / 2 + 22, (42, 26, 12), (243, 217, 168))
            return
        if st == "tertutup":
            tile = a.sprite("grass2", 1.65)
            for ty in range(0, h, tile.get_height()):
                for tx in range(0, w, tile.get_width()):
                    s.blit(tile, (x + tx, y + ty))
            buram(s, (30, 40, 10, 70), (x, y, w, h))
            s.blit(a.sprite("rocks", 0.7), (x + 6, y + h - 40))
            s.blit(a.sprite("mushroom", 0.9), (x + w - 24, y + 14))
            for i in range(7):
                gx, gy = x + 8 + (i * 17) % (w - 14), y + 12 + (i * 29) % (h - 24)
                pygame.draw.line(s, (60, 120, 40), (gx, gy), (gx + math.sin(t * 2 + i) * 2, gy - 9), 2)
            pygame.draw.rect(s, (200, 160, 60), (x - 2, y - 2, w + 4, h + 4), 2, border_radius=4)
            return
        tanah = a.sprite("soil_wet" if info["siram"] else "soil_dry", 1.5)
        for ty in range(0, h, tanah.get_height()):
            for tx in range(0, w, tanah.get_width()):
                s.blit(tanah, (x + tx, y + ty), (0, 0, min(tanah.get_width(), w - tx), min(tanah.get_height(), h - ty)))
        warna = (110, 220, 90) if st == "siap" else (230, 70, 70) if st == "layu" else (112, 72, 34)
        lebar = 4 if st == "siap" and int(t * 3) % 2 == 0 else 3
        pygame.draw.rect(s, warna, (x - 3, y - 3, w + 6, h + 6), lebar, border_radius=5)
        if info["tanaman"]:
            sp_nama = SPRITE_TANAMAN[info["tanaman"]]
            p = max(0.0, min(1.0, self.prog.get(n, 0.0)))
            for i in range(4):
                cx, cy = x + (i % 2) * (w // 2) + w // 4, y + (i // 2) * (h // 2) + h // 2 - 5
                if p < 0.04:
                    for d in (-5, 4):
                        pygame.draw.circle(s, (130, 205, 90), (cx + d, cy - 4 + abs(d)), 2)
                    continue
                base = a.sprite(sp_nama, 1.0)
                fit = min(2.2, 44.0 / base.get_height(), 31.0 / base.get_width())
                sk = fit * (0.35 + 0.65 * round(p * 8) / 8)
                gelap = (130, 120, 90, 255) if st == "layu" else None
                sp = a.sprite(sp_nama, sk, gelap=gelap)
                goyang = math.sin(t * 2 + i + n) * 1.5 if st != "layu" else 0
                loncat = -abs(math.sin(t * 3 + i)) * 2 if st == "siap" else 0
                if st == "layu":
                    sp = pygame.transform.rotate(sp, 18 if i % 2 else -18)
                s.blit(sp, (cx - sp.get_width() / 2 + goyang, cy + 18 - sp.get_height() + loncat))
            if st == "siap" and math.sin(t * 2 + n) > 0.8:
                self.bintang_gambar(s, x + 12 + (n * 7) % 40, y + 10, 6)
            if info["pupuk"]:
                pygame.draw.rect(s, (130, 90, 40), (x + w - 12, y + 4, 8, 8), border_radius=2)
        badge = self.f["kecil"].render(str(n), True, (255, 255, 255))
        pygame.draw.circle(s, (74, 47, 26), (x + 2, y - 6), 10)
        s.blit(badge, (x + 2 - badge.get_width() / 2, y - 6 - badge.get_height() / 2))

    def bintang_gambar(self, s, x, y, r):
        pts = [(x, y - r), (x + r * 0.3, y - r * 0.3), (x + r, y), (x + r * 0.3, y + r * 0.3),
               (x, y + r), (x - r * 0.3, y + r * 0.3), (x - r, y), (x - r * 0.3, y - r * 0.3)]
        pygame.draw.polygon(s, (255, 240, 130), pts)

    def _gembok(self, s, x, y):
        pygame.draw.rect(s, (230, 190, 60), (x - 11, y, 22, 17), border_radius=3)
        pygame.draw.circle(s, (230, 190, 60), (x, y), 8, 3)
        pygame.draw.circle(s, (90, 60, 10), (x, y + 8), 3)

    def gambar(self):
        s = self.surf
        s.blit(self.bg, (0, 0))
        if not self.view:
            return s
        # bunga-bunga kupu-kupu
        for jenis, ar in KANDANG.items():
            k = self.view["kandang"].get(jenis)
            if not k:
                kunci = jenis not in self.level_kandang
                buram(s, (30, 22, 12, 120), (ar[0] + 4, ar[1] + 26, ar[2] - ar[0] - 8, ar[3] - ar[1] - 30), 6)
                self._tag(s, t("w_kandang", j=nm(jenis)), (ar[0] + ar[2]) / 2, (ar[1] + ar[3]) / 2 - 10, (42, 26, 12), (243, 217, 168))
                self._tag(s, t("w_terkunci", n=KANDANG_LEVEL[jenis]) if kunci else t("w_belum"),
                          (ar[0] + ar[2]) / 2, (ar[1] + ar[3]) / 2 + 14, (42, 26, 12), (243, 217, 168))
        for n, info in self.view["petak"].items():
            self._petak(s, n, info)
        semua = [h for lst in self.hewan.values() for h in lst]
        for h in sorted(semua, key=lambda h: h.y):
            h.gambar(s, self.aset)
        s.blit(self.depan, (0, 0))
        for jenis, k in self.view["kandang"].items():
            ar = KANDANG[jenis]
            self._tag(s, f"{nm(jenis)} x{k['jumlah']} \u00b7 {t('w_kenyang') if k['kenyang'] else t('w_lapar')}", (ar[0] + ar[2]) / 2, ar[1] - 6,
                      (63, 107, 31) if k["kenyang"] else (166, 107, 31))
            if k["produk_siap"] > 0:
                naik = math.sin(self.t * 5) * 3
                pygame.draw.circle(s, (255, 230, 120), (ar[2] - 22, int(ar[1] + 30 + naik)), 13)
                pygame.draw.circle(s, (200, 140, 20), (ar[2] - 22, int(ar[1] + 30 + naik)), 13, 2)
                im = self.f["kecil"].render(str(k["produk_siap"]), True, (90, 50, 0))
                s.blit(im, (ar[2] - 22 - im.get_width() / 2, ar[1] + 30 + naik - im.get_height() / 2))
        self._tag(s, t("w_pasar"), 150, 440, (150, 40, 40), (255, 240, 220))
        self.petani.gambar(s, self.aset)
        self._kupu(s)
        for p in self.partikel:
            self._gambar_partikel(s, p)
        if self.sorot:
            pygame.draw.rect(s, (255, 255, 255), self.sorot, 2, border_radius=6)
        for i in range(3):                                   # bayangan awan
            cx = (self.t * (9 + i * 3) + i * 330) % (WW + 300) - 150
            buram(s, (0, 0, 0, 22), (int(cx), 40 + i * 190, 200, 70), 35)
        if self.malam > 0:
            alfa = int(120 * math.sin(math.pi * (1 - self.malam)))
            buram(s, (10, 20, 60, max(0, alfa)), (0, 0, WW, WH))
        return s

    def _kupu(self, s):
        for i, (cx, cy, w) in enumerate([(430, 470, (255, 150, 200)), (600, 330, (255, 220, 90)), (200, 400, (150, 190, 255))]):
            x = cx + 70 * math.sin(self.t * 0.5 + i * 2)
            y = cy + 30 * math.sin(self.t * 0.8 + i)
            f = abs(math.cos(self.t * 14 + i)) * 6 + 1
            pygame.draw.ellipse(s, w, (x - f, y - 4, f, 7))
            pygame.draw.ellipse(s, w, (x, y - 4, f, 7))
            pygame.draw.line(s, (60, 40, 30), (x, y - 3), (x, y + 3), 2)

    def _gambar_partikel(self, s, p):
        a = max(0.0, min(1.0, p["life"] / p["max"]))
        k = p["k"]
        if k == "titik":
            pygame.draw.circle(s, p["w"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * (0.4 + a))))
        elif k == "tetes":
            pygame.draw.line(s, p["w"], (p["x"], p["y"]), (p["x"], p["y"] + 8), 3)
        elif k == "bintang":
            self.bintang_gambar(s, p["x"], p["y"], p["r"] * (0.5 + a))
        elif k == "hati":
            r = p["r"]
            pygame.draw.circle(s, p["w"], (int(p["x"] - r / 2), int(p["y"])), int(r * 0.6))
            pygame.draw.circle(s, p["w"], (int(p["x"] + r / 2), int(p["y"])), int(r * 0.6))
            pygame.draw.polygon(s, p["w"], [(p["x"] - r, p["y"] + 1), (p["x"] + r, p["y"] + 1), (p["x"], p["y"] + r * 1.5)])
        elif k == "teks":
            im = self.f["tebal"].render(p["s"], True, p["w"])
            ba = self.f["tebal"].render(p["s"], True, (255, 255, 255))
            s.blit(ba, (p["x"] - im.get_width() / 2 + 1, p["y"] + 1))
            s.blit(im, (p["x"] - im.get_width() / 2, p["y"]))

    # ------------------------------------------------------------ interaksi
    def cari(self, pos):
        """Objek di bawah kursor (koordinat dunia)."""
        if not self.view:
            return None
        for n in self.view["petak"]:
            r = rect_petak(n)
            if dalam((r[0] - 4, r[1] - 4, r[2] + 8, r[3] + 8), pos):
                return ("petak", n)
        for jenis, ar in KANDANG.items():
            if dalam((ar[0], ar[1], ar[2] - ar[0], ar[3] - ar[1]), pos):
                return ("kandang", jenis)
        if dalam(PASAR_RECT, pos):
            return ("pasar", None)
        return None

    def rect_objek(self, obj):
        if obj[0] == "petak":
            r = rect_petak(obj[1])
            return (r[0] - 4, r[1] - 4, r[2] + 8, r[3] + 8)
        if obj[0] == "kandang":
            ar = KANDANG[obj[1]]
            return (ar[0], ar[1], ar[2] - ar[0], ar[3] - ar[1])
        return PASAR_RECT

    def keterangan(self, obj):
        v = self.view
        if obj[0] == "petak":
            n = obj[1]
            i = v["petak"][n]
            if not i["tersedia"]:
                return [t("k_petak", n=n), t("k_terkunci", l=i["level"])]
            st = i["status"]
            if st == "tertutup":
                return [t("k_petak", n=n), t("k_tertutup"), t("k_buka", n=n)]
            if st == "kosong":
                return [t("k_petak", n=n), t("k_kosong"), t("k_tanam", n=n)]
            baris = [t("k_tanaman", n=n, c=nm(i["tanaman"]))]
            if st == "tumbuh":
                baris += [t("k_tumbuh", u=i["umur"], h=i["hari_tumbuh"]), t("k_siram_sudah") if i["siram"] else t("k_siram_belum")]
            elif st == "siap":
                baris += [t("k_siap"), t("k_panen", n=n)]
            else:
                baris += [t("k_layu")]
            if i["pupuk"]:
                baris.append(t("k_pupuk"))
            return baris
        if obj[0] == "kandang":
            j = obj[1]
            k = v["kandang"].get(j)
            if not k:
                return [t("k_kandang", j=nm(j)), t("k_belum_dibangun"), t("k_bangun", j=nm(j))]
            return [t("k_isi", j=nm(j), n=k["jumlah"]), t("k_kenyang") if k["kenyang"] else t("k_lapar"),
                    t("k_produk", n=k["produk_siap"], p=nm(TERNAK[j]["produk"])), t("k_makan", j=nm(j))]
        harga = [f"{nm(n)}: {rupiah(p)}" for n, p in HARGA_JUAL.items()]
        return [t("k_pasar")] + harga
