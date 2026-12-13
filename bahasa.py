"""
bahasa.py - Dua bahasa (Indonesia / English) untuk seluruh teks yang tampil di Code Farm.

Pakai:  t("kunci", nama=nilai)  -> teks sesuai bahasa yang dipilih pemain di awal.
Nama tanaman, hewan, dan hasil ternak disimpan di dalam game dalam bahasa Indonesia;
nm(...) menampilkannya sesuai bahasa, dan kenal(...) menerima nama dari kedua bahasa.
"""
LANG = "id"


def set_lang(kode):
    global LANG
    LANG = kode if kode in ("id", "en") else "id"


def lang():
    return LANG


def t(kunci, **kw):
    teks = TEKS[kunci][1 if LANG == "en" else 0]
    return teks.format(**kw) if kw else teks


NAMA = {  # nama di dalam game -> (Indonesia, English)
    "wortel": ("wortel", "carrot"), "bit": ("bit", "beet"), "kubis": ("kubis", "cabbage"), "labu": ("labu", "pumpkin"),
    "lobak": ("lobak", "radish"), "gandum": ("gandum", "wheat"), "bunga": ("bunga", "sunflower"),
    "sapi": ("sapi", "cow"), "domba": ("domba", "sheep"), "ayam": ("ayam", "chicken"),
    "susu": ("susu", "milk"), "wol": ("wol", "wool"), "telur": ("telur", "egg"),
}
STATUS = {"tertutup": ("tertutup", "closed"), "kosong": ("kosong", "empty"), "tumbuh": ("tumbuh", "growing"),
          "siap": ("siap", "ready"), "layu": ("layu", "wilted"), "terkunci": ("terkunci", "locked")}
STATUS_KANDANG = {"belum_ada": ("belum_ada", "none"), "lapar": ("lapar", "hungry"), "kenyang": ("kenyang", "full")}
_BALIK = {}
for _k, (_i, _e) in NAMA.items():
    _BALIK[_i] = _k
    _BALIK[_e] = _k


def nm(kunci):
    return NAMA.get(kunci, (kunci, kunci))[1 if LANG == "en" else 0]


def kenal(nama):
    """Nama dari bahasa mana pun -> nama di dalam game (Indonesia)."""
    return _BALIK.get(nama, nama)


def st(status):
    return STATUS[status][1 if LANG == "en" else 0]


def st_kandang(status):
    return STATUS_KANDANG[status][1 if LANG == "en" else 0]


TEKS = {
    # ---------------- engine: pesan aturan game
    "uang_kurang": ("Uang tidak cukup! Butuh {butuh}, uangmu {punya}.", "Not enough money! You need {butuh}, you have {punya}."),
    "petak_angka": ("Nomor petak harus angka bulat, bukan {n!r}.", "The plot number must be a whole number, not {n!r}."),
    "petak_tidak_ada": ("Petak {n} belum tersedia di level ini. Petak yang ada: {ada}.", "Plot {n} is not available at this level. Available plots: {ada}."),
    "hewan_teks": ('Jenis hewan harus berupa teks, contoh: "sapi".', 'The animal type must be text, for example: "cow".'),
    "hewan_tak_dikenal": ("Hewan '{j}' tidak dikenal. Pilihan: {opsi} (huruf kecil semua).", "Unknown animal '{j}'. Options: {opsi} (all lowercase)."),
    "sudah_terbuka": ("Petak {n} sudah terbuka.", "Plot {n} is already open."),
    "buka_ok": ("Membuka lahan petak {n} ({biaya}).", "Opening land on plot {n} ({biaya})."),
    "tanaman_teks": ('Nama tanaman harus berupa teks, contoh: tanam(1, "wortel").', 'The crop name must be text, for example: plant(1, "carrot").'),
    "tanaman_tak_dikenal": ("Tanaman '{c}' tidak dikenal. Pilihan: {opsi}.", "Unknown crop '{c}'. Options: {opsi}."),
    "tanaman_terkunci": ("'{c}' belum bisa ditanam di level ini.", "'{c}' cannot be planted at this level yet."),
    "petak_tertutup": ("Petak {n} masih tertutup. Panggil buka_lahan({n}) dulu.", "Plot {n} is still closed. Call open_land({n}) first."),
    "sudah_ditanami": ("Petak {n} sudah ditanami {c}.", "Plot {n} already has {c} planted."),
    "tanam_ok": ("Menanam {c} di petak {n} ({biaya}).", "Planting {c} on plot {n} ({biaya})."),
    "pupuk_tak_bisa": ("Petak {n} tidak punya tanaman yang sedang tumbuh, jadi tidak bisa dipupuk.", "Plot {n} has no growing crop, so it cannot be fertilized."),
    "sudah_dipupuk": ("Petak {n} sudah dipupuk.", "Plot {n} is already fertilized."),
    "pupuk_ok": ("Memberi pupuk di petak {n}: hasil panen jadi lebih banyak.", "Fertilizing plot {n}: the harvest will be bigger."),
    "air_terbuang": ("Petak {n} tidak ada tanaman yang tumbuh, air terbuang.", "Plot {n} has no growing crop, the water is wasted."),
    "siram_ok": ("Menyiram petak {n}.", "Watering plot {n}."),
    "kecil_siram": ("disiram", "watered"),
    "panen_tertutup": ("Petak {n} masih tertutup, belum ada yang bisa dipanen.", "Plot {n} is still closed, there is nothing to harvest."),
    "panen_kosong": ("Petak {n} kosong, tidak ada yang bisa dipanen.", "Plot {n} is empty, there is nothing to harvest."),
    "panen_layu": ("Tanaman di petak {n} sudah layu karena kurang disiram.", "The crop on plot {n} has wilted from lack of water."),
    "panen_belum": ("Petak {n} belum siap panen ({umur}/{hari} hari). Siram lalu tunggu.", "Plot {n} is not ready yet ({umur}/{hari} days). Water it and wait."),
    "panen_ok": ("Memanen {jumlah} {c} dari petak {n}.", "Harvesting {jumlah} {c} from plot {n}."),
    "kandang_belum": ('Kandang {j} belum dibangun. Panggil bangun_kandang("{j}") dulu.', 'The {j} barn is not built yet. Call build_barn("{j}") first.'),
    "produk_belum": ("Kandang {j} belum menghasilkan {p}. Beri makan dan tunggu beberapa hari.", "The {j} barn has not produced any {p} yet. Feed the animals and wait a few days."),
    "ambil_ok": ("Mengambil {jumlah} {p} dari kandang {j}.", "Collecting {jumlah} {p} from the {j} barn."),
    "barang_teks": ('Nama barang harus berupa teks, contoh: jual("wortel").', 'The item name must be text, for example: sell("carrot").'),
    "barang_tak_dikenal": ("Barang '{b}' tidak dikenal. Pilihan: {opsi}.", "Unknown item '{b}'. Options: {opsi}."),
    "jumlah_angka": ("jumlah harus berupa angka bulat, bukan {j!r}.", "the amount must be a whole number, not {j!r}."),
    "tak_punya": ("Kamu tidak punya {b} untuk dijual.", "You have no {b} to sell."),
    "jumlah_positif": ("Jumlah yang dijual harus lebih dari 0.", "The amount to sell must be greater than 0."),
    "stok_kurang": ("Stok {b} hanya {ada}, tidak cukup untuk menjual {j}.", "Only {ada} {b} in stock, not enough to sell {j}."),
    "jual_ok": ("Menjual {j} {b}: +{total}.", "Selling {j} {b}: +{total}."),
    "jual_kosong": ("Tidak ada {label} untuk dijual.", "There is no {label} to sell."),
    "label_panen": ("hasil panen", "crops"),
    "label_ternak": ("hasil ternak", "livestock products"),
    "kandang_terkunci": ("Kandang {j} belum tersedia di level ini.", "The {j} barn is not available at this level."),
    "kandang_ada": ("Kandang {j} sudah ada.", "The {j} barn already exists."),
    "jumlah_hewan": ("Jumlah hewan harus angka bulat 1 sampai 5.", "The number of animals must be a whole number from 1 to 5."),
    "bangun_ok": ("Membangun kandang {j} berisi {n} ekor ({biaya}).", "Building a {j} barn with {n} animals ({biaya})."),
    "sudah_kenyang": ("Hewan di kandang {j} sudah kenyang hari ini.", "The animals in the {j} barn are already full today."),
    "makan_ok": ("Memberi makan {n} {j} ({biaya}).", "Feeding {n} {j} ({biaya})."),
    "tunggu_range": ("Lama menunggu harus angka bulat 1 sampai 7 hari.", "The waiting time must be a whole number from 1 to 7 days."),
    "layu_event": ("Petak {n} layu karena terlalu lama tidak disiram.", "Plot {n} wilted from going too long without water."),
    "layu_kecil": ("layu!", "wilted!"),
    "produk_event": ("Kandang {j} menghasilkan {p}.", "The {j} barn produced {p}."),
    "produk_kecil": ("{p} siap", "{p} ready"),
    "hari_event": ("Hari ke-{n} dimulai.", "Day {n} begins."),
    "hari_kecil": ("Hari {n}", "Day {n}"),
    "status_hari": ("Hari ke-{h} | Uang: {u}", "Day {h} | Money: {u}"),
    "status_petak": ("  petak {n}: {st} {isi}", "  plot {n}: {st} {isi}"),
    "status_kandang": ("  kandang {j}: {n} ekor, produk siap {p}", "  {j} barn: {n} animals, ready products {p}"),
    "status_stok": ("  stok: {s}", "  stock: {s}"),
    "stok_kosong": ("kosong", "empty"),
    "isi_tumbuh": ("{c} ({u} hari)", "{c} ({u} days)"),
    # ---------------- engine: penjalan kode dan alur
    "kosong_blank": ("Masih ada bagian kosong (___). Isi dulu sebelum menjalankan.", "There is still a blank (___). Fill it in before running."),
    "syn_titikdua": ("Kurang tanda titik dua (:) di akhir baris ini.", "A colon (:) is missing at the end of this line."),
    "syn_sama": ("Untuk membandingkan nilai pakai '==' (dua sama dengan), bukan '='.", "To compare values use '==' (two equal signs), not '='."),
    "syn_kutip": ("Tanda kutip belum ditutup.", "A quotation mark was not closed."),
    "syn_kurung": ("Ada tanda kurung yang belum ditutup.", "A bracket was not closed."),
    "syn_indent": ("Indentasi (jumlah spasi di awal baris) tidak sesuai.", "The indentation (spaces at the start of the line) is wrong."),
    "syn_umum": ("Kesalahan penulisan: {m}", "Syntax mistake: {m}"),
    "modul_dilarang": ("Modul '{n}' tidak boleh dipakai di game ini.", "The module '{n}' is not allowed in this game."),
    "name_error": ("Nama '{n}' belum dibuat. Cek ejaan atau pastikan sudah diisi nilainya.", "The name '{n}' has not been defined. Check the spelling or make sure it has a value."),
    "index_error": ("Indeks list di luar jangkauan. Ingat, indeks list dimulai dari 0.", "List index out of range. Remember, list indexes start at 0."),
    "waktu_habis": ("Program berjalan terlalu lama (mungkin ada loop tanpa akhir).", "The program ran for too long (maybe an endless loop)."),
    "misi_ev": ("Misi selesai! Bonus {b}.", "Mission complete! Bonus {b}."),
    "tamat_kode": ("# Selamat! Semua level sudah selesai.\n", "# Congratulations! All levels are complete.\n"),
    "info_tamat": ("Tamat", "The End"),
    "info_tamat_u": ("Semua level selesai!", "All levels complete!"),
    "info_bebas": ("Mode Bebas", "Free Mode"),
    "info_bebas_u": ("Kumpulkan {t} untuk impian {n}.", "Collect {t} for the dream: {n}."),
    # ---------------- dunia (peta)
    "w_kandang": ("kandang {j}", "{j} barn"),
    "w_terkunci": ("terkunci Lv {n}", "locked Lv {n}"),
    "w_belum": ("belum dibangun", "not built yet"),
    "w_kenyang": ("kenyang", "full"),
    "w_lapar": ("lapar", "hungry"),
    "w_pasar": ("PASAR", "MARKET"),
    "k_petak": ("Petak {n}", "Plot {n}"),
    "k_terkunci": ("Terkunci, terbuka di Level {l}", "Locked, unlocks at Level {l}"),
    "k_tertutup": ("Masih tertutup rumput.", "Still covered with weeds."),
    "k_buka": ("Panggil buka_lahan({n})", "Call open_land({n})"),
    "k_kosong": ("Kosong, siap ditanami.", "Empty, ready to plant."),
    "k_tanam": ('tanam({n}, "wortel")', 'plant({n}, "carrot")'),
    "k_tanaman": ("Petak {n}: {c}", "Plot {n}: {c}"),
    "k_tumbuh": ("Tumbuh {u}/{h} hari", "Growing {u}/{h} days"),
    "k_siram_sudah": ("Sudah disiram hari ini", "Already watered today"),
    "k_siram_belum": ("Belum disiram hari ini", "Not watered today"),
    "k_siap": ("Siap dipanen!", "Ready to harvest!"),
    "k_panen": ("panen({n})", "harvest({n})"),
    "k_layu": ("Layu karena kurang air.", "Wilted from lack of water."),
    "k_pupuk": ("Sudah dipupuk", "Already fertilized"),
    "k_kandang": ("Kandang {j}", "{j} barn"),
    "k_belum_dibangun": ("Belum dibangun", "Not built yet"),
    "k_bangun": ('bangun_kandang("{j}", 2)', 'build_barn("{j}", 2)'),
    "k_isi": ("Kandang {j}: {n} ekor", "{j} barn: {n} animals"),
    "k_kenyang": ("Kenyang", "Full"),
    "k_lapar": ("Lapar, beri makan", "Hungry, feed them"),
    "k_produk": ("Produk siap: {n} {p}", "Ready: {n} {p}"),
    "k_makan": ('beri_makan("{j}")', 'feed("{j}")'),
    "k_pasar": ("Pasar - harga jual per buah", "Market - selling price each"),
    # ---------------- aplikasi
    "m_modes": ("1 Isi Potongan|2 Tulis Kode|3 Perbaiki Bug", "1 Fill the Blanks|2 Write Code|3 Fix the Bugs"),
    "m_ikon": ("Benih|Pupuk|Air|Panen|Pakan", "Seeds|Fertilizer|Water|Harvest|Feed"),
    "m_tips": ("Tips: klik petak atau kandang di peta untuk memasukkan nomornya ke editor. Tekan F5 untuk menjalankan kode.",
               "Tip: click a plot or barn on the map to put its number into the editor. Press F5 to run your code."),
    "m_run": ("> Menjalankan kode...", "> Running code..."),
    "m_done": ("Kode selesai dijalankan.", "Code finished running."),
    "m_err_baris": ("Baris {n}: [{j}] {p}", "Line {n}: [{j}] {p}"),
    "m_j_game": ("Aturan Game", "Game Rule"),
    "m_j_kosong": ("Kosong", "Blank"),
    "m_btn_run": ("Jalankan  (F5)", "Run  (F5)"),
    "m_btn_clue": ("Clue", "Hint"),
    "m_btn_fungsi": ("Fungsi", "Functions"),
    "m_btn_reset": ("Reset", "Reset"),
    "m_btn_ulang": ("Ulang", "Restart"),
    "m_impian": ("Impian {p}: {n}  \u2014  {a} / {b}", "{p}'s dream: {n}  \u2014  {a} / {b}"),
    "m_hari": ("Hari {n}", "Day {n}"),
    "m_misi_judul": ("Misi {a}/{b}: {j}", "Mission {a}/{b}: {j}"),
    "m_laci": ("Klik untuk menyisipkan contoh kode ke editor", "Click to insert example code into the editor"),
    "m_tip_host": ("Klik untuk bicara atau minta clue", "Click to talk or ask for a hint"),
    "m_toast_petak": ("Nomor petak {n} dimasukkan ke editor", "Plot number {n} added to the editor"),
    "m_toast_nama": ('"{n}" dimasukkan ke editor', '"{n}" added to the editor'),
    "m_ulang_judul": ("Mulai ulang?", "Start over?"),
    "m_ulang_pesan": ("Semua progres akan dihapus dan game kembali ke Level 1.", "All progress will be deleted and the game goes back to Level 1."),
    "m_ya_ulang": ("Ya, ulang", "Yes, restart"),
    "m_batal": ("Batal", "Cancel"),
    "m_clue_tanya": ("Mau minta clue ke siapa? Jatah tiap orang 3 kali sehari.", "Who do you want a hint from? Each of us gives 3 hints a day."),
    "m_pil_nayla": ("Nayla (petunjuk halus) \u00b7 sisa {n}", "Nayla (gentle nudge) \u00b7 {n} left"),
    "m_pil_letisia": ("Letisia (lebih jelas) \u00b7 sisa {n}", "Letisia (clearer) \u00b7 {n} left"),
    "m_pil_polin": ("Polin (hampir jawaban) \u00b7 sisa {n}", "Polin (almost the answer) \u00b7 {n} left"),
    "m_pil_clue": ("Minta clue (sisa {n})", "Ask for a hint ({n} left)"),
    "m_pil_ngobrol": ("Ngobrol santai", "Just chat"),
    "m_pil_tidak": ("Tidak, lanjut saja", "No thanks, carry on"),
    "m_pil_minta": ("Minta clue", "Ask for a hint"),
    "m_pil_sendiri": ("Coba lagi sendiri", "Try again myself"),
    "m_inv_benih": ("Benih: tanaman yang sedang tumbuh", "Seeds: crops that are growing"),
    "m_inv_pupuk": ("Pupuk: petak yang sudah dipupuk", "Fertilizer: plots already fertilized"),
    "m_inv_air": ("Air: petak yang sudah disiram hari ini", "Water: plots already watered today"),
    "m_inv_pakan": ("Pakan: kandang yang sudah kenyang", "Feed: barns where the animals are full"),
    "m_inv_panen": ("Hasil panen & ternak", "Harvest & livestock products"),
    "m_inv_kosong": ("(kosong)", "(empty)"),
    "o_esc": ("Esc: lewati", "Esc: skip"),
    "o_klik": ("klik / Enter", "click / Enter"),
}


def rupiah(n):
    s = f"{int(n):,}"
    return "Rp " + (s.replace(",", ".") if LANG == "id" else s)
