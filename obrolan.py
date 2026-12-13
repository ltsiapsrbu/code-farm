"""obrolan.py - Mesin obrolan antar host: adegan interaktif (dengan pilihan) dan gelembung spontan."""
import math

import pygame

from bahasa import t

CPS = 52                                   # kecepatan mesin ketik (huruf per detik)
NAMA = {1: "Nayla", 2: "Letisia", 3: "Polin"}
WARNA = {1: (150, 70, 100), 2: (214, 100, 140), 3: (64, 104, 178)}
KREM, COKELAT, COKELAT_TUA, EMAS = (251, 241, 214), (138, 90, 43), (74, 47, 26), (255, 215, 94)


def dalam(r, p):
    return r[0] <= p[0] < r[0] + r[2] and r[1] <= p[1] < r[1] + r[3]


def bungkus(teks, font, lebar):
    hasil, baris = [], ""
    for kata in teks.split(" "):
        coba = (baris + " " + kata).strip()
        if font.size(coba)[0] <= lebar or not baris:
            baris = coba
        else:
            hasil.append(baris)
            baris = kata
    return hasil + [baris] if baris else hasil


class Obrolan:
    PANEL = (452, 468, 816, 148)

    def __init__(self, app):
        self.app = app
        self.adegan, self.antre = None, []
        self.gel, self.antre_gel = None, []
        self.slide = 0.0

    # ------------------------------------------------------------ status
    def aktif(self):
        return self.adegan is not None

    def ada_gelembung(self):
        return self.gel is not None or bool(self.antre_gel)

    def penutur(self):
        if self.adegan:
            return self.adegan["lines"][self.adegan["i"]]["host"]
        if self.gel:
            return self.gel["lines"][self.gel["i"]]["host"]
        return None

    # ------------------------------------------------------------ memulai
    def mulai(self, lines, selesai=None):
        """Adegan interaktif: menghentikan permainan sampai selesai."""
        if not lines:
            return
        self.gel, self.antre_gel = None, []
        item = dict(lines=lines, i=0, t=0.0, selesai=selesai)
        if self.adegan is None:
            self.adegan, self.slide = item, 0.0
            self._eks(lines[0])
        else:
            self.antre.append(item)

    def gelembung(self, lines):
        """Obrolan spontan: muncul sendiri, hilang sendiri, tidak mengganggu permainan."""
        if not lines or self.adegan:
            return
        item = dict(lines=lines, i=0, t=0.0)
        if self.gel is None:
            self.gel = item
            self._eks(lines[0])
        else:
            self.antre_gel.append(item)

    def _eks(self, line):
        self.app.eks[line["host"]] = line["eks"]

    # ------------------------------------------------------------ update
    def update(self, dt):
        if self.adegan:
            self.slide = min(1.0, self.slide + dt * 4.0)
            self.adegan["t"] += dt
        if self.gel:
            self.gel["t"] += dt
            teks = self.gel["lines"][self.gel["i"]]["teks"]
            if self.gel["t"] > 1.6 + len(teks) * 0.05:
                self._maju_gel()

    def _maju_gel(self):
        g = self.gel
        g["i"] += 1
        g["t"] = 0.0
        if g["i"] >= len(g["lines"]):
            self.gel = self.antre_gel.pop(0) if self.antre_gel else None
            if self.gel:
                self._eks(self.gel["lines"][0])
        else:
            self._eks(g["lines"][g["i"]])

    def _ketik_selesai(self):
        a = self.adegan
        return int(a["t"] * CPS) >= len(a["lines"][a["i"]]["teks"])

    # ------------------------------------------------------------ input
    def maju(self):
        a = self.adegan
        if not a:
            return
        baris = a["lines"][a["i"]]
        if not self._ketik_selesai():
            a["t"] = 999.0
            return
        if baris.get("pilihan"):
            return
        a["i"] += 1
        a["t"] = 0.0
        if a["i"] >= len(a["lines"]):
            self._tutup()
        else:
            self._eks(a["lines"][a["i"]])

    def pilih(self, k):
        a = self.adegan
        if not a or not self._ketik_selesai():
            return
        pil = a["lines"][a["i"]].get("pilihan") or []
        if 0 <= k < len(pil):
            fn = pil[k][1]
            self._tutup(panggil=False)
            if fn:
                fn()

    def lewati(self):
        a = self.adegan
        if a and not any(l.get("pilihan") for l in a["lines"][a["i"]:]):
            self._tutup()
        elif a:
            a["i"] = len(a["lines"]) - 1
            a["t"] = 999.0
            self._eks(a["lines"][a["i"]])

    def _tutup(self, panggil=True):
        a = self.adegan
        self.adegan = self.antre.pop(0) if self.antre else None
        self.slide = 0.0 if self.adegan else 1.0
        if self.adegan:
            self._eks(self.adegan["lines"][0])
        if panggil and a and a.get("selesai"):
            a["selesai"]()

    def rect_pilihan(self, k, n):
        x, y, w, h = self.PANEL
        return (x + w - 372, y - 14 - (n - k) * 42, 360, 36)

    def klik(self, p):
        """Mengembalikan True kalau klik dipakai oleh obrolan."""
        if self.adegan:
            baris = self.adegan["lines"][self.adegan["i"]]
            pil = baris.get("pilihan") or []
            if pil and self._ketik_selesai():
                for k in range(len(pil)):
                    if dalam(self.rect_pilihan(k, len(pil)), p):
                        self.pilih(k)
                        return True
                return True
            self.maju()
            return True
        if self.gel:
            r = self._rect_gelembung()
            if r and dalam(r, p):
                self._maju_gel()
                return True
        return False

    # ------------------------------------------------------------ gambar
    def gambar(self, s):
        if self.adegan:
            self._gambar_adegan(s)
        elif self.gel:
            self._gambar_gelembung(s)

    def _teks_ketik(self, lines_wrap, jumlah):
        sisa, hasil = jumlah, []
        for b in lines_wrap:
            hasil.append(b[:max(0, sisa)])
            sisa -= len(b) + 1
        return hasil

    def _gambar_adegan(self, s):
        app, a = self.app, self.adegan
        f = app.f
        ease = 1 - (1 - self.slide) ** 3
        gelap = pygame.Surface((840, 576), pygame.SRCALPHA)
        gelap.fill((0, 0, 0, int(95 * ease)))
        s.blit(gelap, (440, 52))
        x, y, w, h = self.PANEL
        y += int((1 - ease) * 200)
        baris = a["lines"][a["i"]]
        host = baris["host"]
        warna = WARNA[host]
        pygame.draw.rect(s, (0, 0, 0), (x + 3, y + 5, w, h), border_radius=18)
        pygame.draw.rect(s, KREM, (x, y, w, h), border_radius=18)
        pygame.draw.rect(s, warna, (x, y, w, h), 5, border_radius=18)
        ava = app.aset.host(host, app.idx_eks(host, baris["eks"]), 168)
        s.blit(ava, (x + 6, y - 62 + math.sin(app.t * 3) * 2))
        nama = f["judul"].render(NAMA[host], True, (255, 255, 255))
        pygame.draw.rect(s, warna, (x + 184, y - 15, nama.get_width() + 34, 32), border_radius=16)
        s.blit(nama, (x + 201, y - 9))
        jml = int(a["t"] * CPS)
        pecah = bungkus(baris["teks"], f["sedang"], 600)
        for i, b in enumerate(self._teks_ketik(pecah, jml)):
            s.blit(f["sedang"].render(b, True, COKELAT_TUA), (x + 190, y + 28 + i * 21))
        selesai = self._ketik_selesai()
        pil = baris.get("pilihan") or []
        if selesai and not pil:
            naik = math.sin(app.t * 6) * 3
            pygame.draw.polygon(s, warna, [(x + w - 40, y + h - 30 + naik), (x + w - 24, y + h - 30 + naik), (x + w - 32, y + h - 18 + naik)])
            s.blit(f["kecil2"].render(t("o_klik"), True, (150, 120, 90)), (x + w - 104, y + h - 36 + naik))
        s.blit(f["kecil2"].render(t("o_esc"), True, (170, 140, 110)), (x + w - 92, y + 8))
        if selesai and pil:
            p = app.ke_logika(pygame.mouse.get_pos())
            for k, (label, _) in enumerate(pil):
                r = self.rect_pilihan(k, len(pil))
                r = (r[0], r[1] + int((1 - ease) * 200), r[2], r[3])
                hover = dalam(r, p)
                pygame.draw.rect(s, (0, 0, 0), (r[0] + 2, r[1] + 3, r[2], r[3]), border_radius=12)
                pygame.draw.rect(s, EMAS if hover else KREM, (r[0], r[1], r[2], r[3]), border_radius=12)
                pygame.draw.rect(s, warna, (r[0], r[1], r[2], r[3]), 3, border_radius=12)
                lb = f["tebal"].render(f"{k + 1}.  {label}", True, COKELAT_TUA)
                s.blit(lb, (r[0] + 14, r[1] + r[3] / 2 - lb.get_height() / 2))

    def _rect_gelembung(self):
        if not self.gel:
            return None
        app, f = self.app, self.app.f
        baris = self.gel["lines"][self.gel["i"]]
        pecah = bungkus(baris["teks"], f["sedang"], 300)
        lebar = max(f["sedang"].size(b)[0] for b in pecah) + 28
        tinggi = len(pecah) * 18 + 18
        hc = app.rect_host(baris["host"])
        x = max(452, min(hc[0] + hc[2] / 2 - lebar / 2, 1268 - lebar))
        y = hc[1] - 34 - tinggi
        return (int(x), int(y), int(lebar), int(tinggi))

    def _gambar_gelembung(self, s):
        app, f = self.app, self.app.f
        baris = self.gel["lines"][self.gel["i"]]
        r = self._rect_gelembung()
        waktu = self.gel["t"]
        pop = min(1.0, waktu * 7)
        naik = int((1 - pop) * 14)
        x, y, w, h = r[0], r[1] + naik, r[2], r[3]
        warna = WARNA[baris["host"]]
        hc = app.rect_host(baris["host"])
        cx = hc[0] + hc[2] / 2
        pygame.draw.rect(s, (0, 0, 0), (x + 2, y + 4, w, h), border_radius=14)
        pygame.draw.polygon(s, KREM, [(cx - 9, y + h - 2), (cx + 9, y + h - 2), (cx, y + h + 12)])
        pygame.draw.rect(s, KREM, (x, y, w, h), border_radius=14)
        pygame.draw.rect(s, warna, (x, y, w, h), 3, border_radius=14)
        pecah = bungkus(baris["teks"], f["sedang"], 300)
        for i, b in enumerate(self._teks_ketik(pecah, int(waktu * 70))):
            s.blit(f["sedang"].render(b, True, COKELAT_TUA), (x + 14, y + 9 + i * 18))
