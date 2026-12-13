"""editor.py - Editor kode sederhana untuk pygame (kursor, seleksi, copy-paste, undo, auto-indent)."""
import re

import pygame

from engine import SEMUA_API as NAMA_API

KATA_KUNCI = set("and as def elif else for from if import in not or pass return while True False None "
                 "break continue".split())
POLA = re.compile(r"(?P<com>#.*)|(?P<str>\"[^\"\n]*\"?|'[^'\n]*'?)|(?P<blank>_{3,})|(?P<num>\b\d+\b)|(?P<id>\b[A-Za-z_]\w*\b)|(?P<lain>.)")
WARNA = {"kw": (199, 146, 234), "str": (195, 232, 141), "com": (110, 124, 150), "num": (247, 140, 108),
         "fn": (130, 170, 255), "blank": (255, 215, 94), "teks": (230, 233, 239)}


class Editor:
    def __init__(self, rect, font):
        self.x, self.y, self.w, self.h = rect
        self.font = font
        self.cw = font.size("M")[0]
        self.lh = font.get_height() + 5
        self.gutter = 40
        self.surf = pygame.Surface((self.w, self.h))
        self.lines = [""]
        self.cy = self.cx = 0
        self.sel = None
        self.scroll = self.hscroll = 0
        self.err = None
        self.undo = []
        self.klip = ""
        self.cache = {}
        self.sedang_seret = False
        self.waktu = 0.0

    # ----------------------------------------------------------- data
    def set_text(self, teks):
        self.lines = teks.split("\n") or [""]
        self.cy, self.cx, self.sel, self.err = 0, 0, None, None
        self.scroll = self.hscroll = 0
        self.undo = []

    def get_text(self):
        return "\n".join(self.lines)

    def baris_terlihat(self):
        return (self.h - 8) // self.lh

    def _simpan_undo(self):
        self.undo.append((list(self.lines), self.cy, self.cx))
        del self.undo[:-80]

    def _urut_sel(self):
        a, b = self.sel, (self.cy, self.cx)
        return (a, b) if a <= b else (b, a)

    def teks_terpilih(self):
        if not self.sel or self.sel == (self.cy, self.cx):
            return ""
        (r1, c1), (r2, c2) = self._urut_sel()
        if r1 == r2:
            return self.lines[r1][c1:c2]
        return "\n".join([self.lines[r1][c1:]] + self.lines[r1 + 1:r2] + [self.lines[r2][:c2]])

    def _hapus_sel(self):
        if not self.sel or self.sel == (self.cy, self.cx):
            self.sel = None
            return False
        (r1, c1), (r2, c2) = self._urut_sel()
        self.lines[r1:r2 + 1] = [self.lines[r1][:c1] + self.lines[r2][c2:]]
        self.cy, self.cx, self.sel = r1, c1, None
        return True

    def sisip(self, teks):
        self._simpan_undo()
        self._hapus_sel()
        bagian = teks.replace("\r", "").split("\n")
        kini = self.lines[self.cy]
        depan, belakang = kini[:self.cx], kini[self.cx:]
        if len(bagian) == 1:
            self.lines[self.cy] = depan + bagian[0] + belakang
            self.cx += len(bagian[0])
        else:
            baru = [depan + bagian[0]] + bagian[1:-1] + [bagian[-1] + belakang]
            self.lines[self.cy:self.cy + 1] = baru
            self.cy += len(bagian) - 1
            self.cx = len(bagian[-1])
        self._terlihat()

    def sisip_baris(self, teks):
        """Menyisipkan potongan kode di baris baru (dipakai tombol Fungsi)."""
        if self.lines[self.cy].strip():
            self.cx = len(self.lines[self.cy])
            self.sisip("\n" + re.match(r" *", self.lines[self.cy]).group(0) + teks)
        else:
            self.sisip(teks)

    # ----------------------------------------------------------- input
    def _terlihat(self):
        n = self.baris_terlihat()
        self.cy = max(0, min(self.cy, len(self.lines) - 1))
        self.cx = max(0, min(self.cx, len(self.lines[self.cy])))
        if self.cy < self.scroll:
            self.scroll = self.cy
        if self.cy >= self.scroll + n:
            self.scroll = self.cy - n + 1
        lebar = (self.w - self.gutter - 12) // self.cw
        if self.cx < self.hscroll:
            self.hscroll = self.cx
        if self.cx > self.hscroll + lebar:
            self.hscroll = self.cx - lebar

    def _pindah(self, dr, dc, geser, absolut=None):
        if geser and self.sel is None:
            self.sel = (self.cy, self.cx)
        if not geser:
            self.sel = None
        if absolut:
            self.cy, self.cx = absolut
        else:
            self.cx += dc
            self.cy += dr
            if dc and self.cx < 0 and self.cy > 0:
                self.cy -= 1
                self.cx = len(self.lines[self.cy])
            elif dc and self.cx > len(self.lines[self.cy]) and self.cy < len(self.lines) - 1:
                self.cy += 1
                self.cx = 0
        self._terlihat()

    def tombol(self, ev, mods):
        """Menangani KEYDOWN. Mengembalikan True kalau tombol dipakai editor."""
        k = ev.key
        ctrl, geser = bool(mods & pygame.KMOD_CTRL), bool(mods & pygame.KMOD_SHIFT)
        self.err = None
        if ctrl:
            if k == pygame.K_a:
                self.sel, self.cy, self.cx = (0, 0), len(self.lines) - 1, len(self.lines[-1])
            elif k in (pygame.K_c, pygame.K_x):
                self.klip = self.teks_terpilih() or self.klip
                self._salin_sistem(self.klip)
                if k == pygame.K_x and self.teks_terpilih():
                    self._simpan_undo()
                    self._hapus_sel()
            elif k == pygame.K_v:
                self.sisip(self._tempel_sistem() or self.klip)
            elif k == pygame.K_z and self.undo:
                self.lines, self.cy, self.cx = self.undo.pop()
                self.sel = None
            elif k == pygame.K_RETURN:
                return False
            self._terlihat()
            return True
        if k == pygame.K_LEFT:
            self._pindah(0, -1, geser)
        elif k == pygame.K_RIGHT:
            self._pindah(0, 1, geser)
        elif k == pygame.K_UP:
            self._pindah(-1, 0, geser)
        elif k == pygame.K_DOWN:
            self._pindah(1, 0, geser)
        elif k == pygame.K_HOME:
            self._pindah(0, 0, geser, (self.cy, 0))
        elif k == pygame.K_END:
            self._pindah(0, 0, geser, (self.cy, len(self.lines[self.cy])))
        elif k == pygame.K_PAGEUP:
            self._pindah(-self.baris_terlihat(), 0, geser)
        elif k == pygame.K_PAGEDOWN:
            self._pindah(self.baris_terlihat(), 0, geser)
        elif k == pygame.K_BACKSPACE:
            self._simpan_undo()
            if not self._hapus_sel():
                if self.cx > 0:
                    depan = self.lines[self.cy][:self.cx]
                    n = (self.cx % 4 or 4) if depan.strip() == "" else 1
                    self.lines[self.cy] = depan[:-n] + self.lines[self.cy][self.cx:]
                    self.cx -= n
                elif self.cy > 0:
                    self.cx = len(self.lines[self.cy - 1])
                    self.lines[self.cy - 1] += self.lines.pop(self.cy)
                    self.cy -= 1
            self._terlihat()
        elif k == pygame.K_DELETE:
            self._simpan_undo()
            if not self._hapus_sel():
                if self.cx < len(self.lines[self.cy]):
                    self.lines[self.cy] = self.lines[self.cy][:self.cx] + self.lines[self.cy][self.cx + 1:]
                elif self.cy < len(self.lines) - 1:
                    self.lines[self.cy] += self.lines.pop(self.cy + 1)
        elif k == pygame.K_RETURN:
            indent = re.match(r" *", self.lines[self.cy]).group(0)
            if self.lines[self.cy][:self.cx].rstrip().endswith(":"):
                indent += "    "
            self.sisip("\n" + indent)
        elif k == pygame.K_TAB:
            self.sisip("    ")
        elif ev.unicode and ev.unicode.isprintable():
            self.sisip(ev.unicode)
        else:
            return False
        self._terlihat()
        return True

    def _salin_sistem(self, teks):
        try:
            pygame.scrap.init()
            pygame.scrap.put(pygame.SCRAP_TEXT, teks.encode("utf-8"))
        except Exception:
            pass

    def _tempel_sistem(self):
        try:
            pygame.scrap.init()
            data = pygame.scrap.get(pygame.SCRAP_TEXT)
            return data.decode("utf-8", "ignore").replace("\x00", "") if data else ""
        except Exception:
            return ""

    def _posisi(self, pos):
        r = self.scroll + int((pos[1] - self.y - 4) // self.lh)
        r = max(0, min(r, len(self.lines) - 1))
        c = int(round((pos[0] - self.x - self.gutter - 6) / self.cw)) + self.hscroll
        return r, max(0, min(c, len(self.lines[r])))

    def klik(self, pos, geser=False):
        r, c = self._posisi(pos)
        if geser and self.sel is None:
            self.sel = (self.cy, self.cx)
        elif not geser:
            self.sel = (r, c)
        self.cy, self.cx = r, c
        self.sedang_seret = True
        self.err = None

    def seret(self, pos):
        if self.sedang_seret:
            self.cy, self.cx = self._posisi(pos)
            self._terlihat()

    def lepas(self):
        self.sedang_seret = False
        if self.sel == (self.cy, self.cx):
            self.sel = None

    def roda(self, dy):
        self.scroll = max(0, min(self.scroll - dy * 2, max(0, len(self.lines) - self.baris_terlihat())))

    def di_dalam(self, pos):
        return self.x <= pos[0] < self.x + self.w and self.y <= pos[1] < self.y + self.h

    # ----------------------------------------------------------- gambar
    def _teks(self, s, warna):
        kunci = (s, warna)
        if kunci not in self.cache:
            if len(self.cache) > 800:
                self.cache.clear()
            self.cache[kunci] = self.font.render(s, True, warna)
        return self.cache[kunci]

    def gambar(self, layar, dt, fokus=True):
        self.waktu += dt
        s = self.surf
        s.fill((20, 25, 35))
        pygame.draw.rect(s, (28, 34, 46), (0, 0, self.gutter, self.h))
        n = self.baris_terlihat()
        sel = self._urut_sel() if self.sel and self.sel != (self.cy, self.cx) else None
        for i in range(n):
            r = self.scroll + i
            if r >= len(self.lines):
                break
            y = 4 + i * self.lh
            teks = self.lines[r]
            if self.err == r:
                pygame.draw.rect(s, (90, 34, 40), (self.gutter, y - 1, self.w - self.gutter, self.lh))
            if sel and sel[0][0] <= r <= sel[1][0]:
                a = sel[0][1] if r == sel[0][0] else 0
                b = sel[1][1] if r == sel[1][0] else len(teks) + 1
                pygame.draw.rect(s, (50, 80, 130), (self.gutter + 6 + (a - self.hscroll) * self.cw, y - 1,
                                                    max(1, (b - a) * self.cw), self.lh))
            nomor = self._teks(str(r + 1), (255, 107, 107) if self.err == r else (86, 98, 124))
            s.blit(nomor, (self.gutter - 8 - nomor.get_width(), y))
            for m in POLA.finditer(teks):
                tag, kata = m.lastgroup, m.group(0)
                if tag == "id":
                    tag = "kw" if kata in KATA_KUNCI else "fn" if kata in NAMA_API else "teks"
                elif tag == "lain":
                    tag = "teks"
                x = self.gutter + 6 + (m.start() - self.hscroll) * self.cw
                if x + len(kata) * self.cw < self.gutter or x > self.w:
                    continue
                if tag == "blank":
                    pygame.draw.rect(s, (58, 63, 32), (x, y - 1, len(kata) * self.cw, self.lh))
                s.blit(self._teks(kata, WARNA[tag]), (x, y))
        if fokus and int(self.waktu * 2) % 2 == 0 and self.scroll <= self.cy < self.scroll + n:
            cx = self.gutter + 6 + (self.cx - self.hscroll) * self.cw
            y = 4 + (self.cy - self.scroll) * self.lh
            pygame.draw.rect(s, (255, 215, 94), (cx, y - 1, 2, self.lh))
        layar.blit(s, (self.x, self.y))
