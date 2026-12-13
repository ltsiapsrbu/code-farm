"""assets.py - Memuat sprite dari folder assets/ (hasil potongan asset pack)."""
import os

import pygame

BASE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(BASE, "assets")
SPRITE = os.path.join(FOLDER, "sprites")

# nama tanaman di game -> nama file sprite
SPRITE_TANAMAN = {"wortel": "carrot", "bit": "beet", "kubis": "cabbage", "labu": "pumpkin",
                  "lobak": "radish", "gandum": "wheat", "bunga": "sunflower"}
# jenis hewan -> daftar sprite yang dipakai (bergantian)
SPRITE_HEWAN = {"sapi": ["cow", "cow_brown"], "domba": ["sheep", "sheep_tan", "lamb"],
                "ayam": ["hen_white", "hen_brown", "hen_white2", "chick_red"]}


class Aset:
    def __init__(self):
        self.mentah, self.cache = {}, {}
        if os.path.isdir(SPRITE):
            for f in sorted(os.listdir(SPRITE)):
                if f.endswith(".png"):
                    self.mentah[f[:-4]] = pygame.image.load(os.path.join(SPRITE, f)).convert_alpha()
        self.sheet_host = self._muat("hosts.png")
        self.sheet_ikon = self._muat("icons.png")

    @staticmethod
    def _muat(nama):
        path = os.path.join(FOLDER, nama)
        return pygame.image.load(path).convert_alpha() if os.path.exists(path) else None

    def sprite(self, nama, skala=1.0, flip=False, gelap=None):
        """Mengambil sprite (diskalakan tanpa blur supaya tetap pixel-art)."""
        kunci = (nama, round(skala, 3), flip, gelap)
        if kunci not in self.cache:
            im = self.mentah.get(nama)
            if im is None:                      # gambar belum ada: kotak pengganti
                im = pygame.Surface((24, 24), pygame.SRCALPHA)
                im.fill((200, 80, 80, 255))
            w, h = max(1, int(im.get_width() * skala)), max(1, int(im.get_height() * skala))
            im = pygame.transform.scale(im, (w, h))
            if flip:
                im = pygame.transform.flip(im, True, False)
            if gelap:
                im = im.copy()
                im.fill(gelap, special_flags=pygame.BLEND_RGBA_MULT)
            self.cache[kunci] = im
        return self.cache[kunci]

    def host(self, host_no, ekspresi, ukuran):
        kunci = ("host", host_no, ekspresi, ukuran)
        if kunci not in self.cache:
            out = pygame.Surface((ukuran, ukuran), pygame.SRCALPHA)
            if self.sheet_host:
                col, row = (host_no - 1) * 2 + ekspresi % 2, ekspresi // 2
                sel = pygame.Surface((256, 256), pygame.SRCALPHA)
                sel.blit(self.sheet_host, (0, 0), (col * 256, row * 256, 256, 256))
                out = pygame.transform.smoothscale(sel, (ukuran, ukuran))
            self.cache[kunci] = out
        return self.cache[kunci]

    def ikon(self, i, ukuran):
        kunci = ("ikon", i, ukuran)
        if kunci not in self.cache:
            out = pygame.Surface((ukuran, ukuran), pygame.SRCALPHA)
            if self.sheet_ikon:
                sel = pygame.Surface((96, 96), pygame.SRCALPHA)
                sel.blit(self.sheet_ikon, (0, 0), (i * 96, 0, 96, 96))
                out = pygame.transform.smoothscale(sel, (ukuran, ukuran))
            self.cache[kunci] = out
        return self.cache[kunci]
