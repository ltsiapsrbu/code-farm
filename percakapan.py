"""
percakapan.py - Naskah obrolan Nayla (1), Letisia (2), dan Polin (3).

Karakter:  Nayla  = sabar dan lembut, suka menjelaskan konsep
           Letisia = ceria dan blak-blakan, sedikit galak
           Polin  = santai dan jahil, suka bercanda

Satu baris obrolan = (nomor host, ekspresi, teks). Teks boleh memakai {impian}, {target},
{pemilik}, {uang}, {judul}, {pesan}, {baris}, {gagal}, {n}. Ekspresi: normal, senang, tawa,
kaget, mikir, clue, kesal, datar. Mau menambah obrolan? Tambahkan saja ke daftar di bawah.
"""
import random

NAMA = {1: "Nayla", 2: "Letisia", 3: "Polin"}


def susun(baris, ctx=None):
    """Mengubah daftar tuple menjadi daftar baris obrolan siap tampil."""
    ctx = ctx or {}
    hasil = []
    for h, eks, teks in baris:
        try:
            teks = teks.format(**ctx)
        except (KeyError, IndexError):
            pass
        hasil.append(dict(host=h, eks=eks, teks=teks, pilihan=None))
    return hasil


def lain(h, rng):
    return rng.choice([x for x in (1, 2, 3) if x != h])


# ------------------------------------------------------------------ pembukaan & penutup level
INTRO = [
    [(3, "senang", "Haloo! Selamat datang di Code Farm! Aku Polin, tukang bikin ribut di sini."),
     (1, "normal", "Hush. Aku Nayla. Di sini semua pekerjaan kebun dikerjakan lewat kode Python, bukan klik-klik."),
     (2, "senang", "Dan aku Letisia! Tujuan kita: kumpulin {target} supaya {pemilik} bisa beli {impian}."),
     (1, "senang", "Impian itu punyaku, jadi tolong bantu ya. Kami bertiga akan menemanimu terus."),
     (3, "tawa", "Tenang, ada misi latihan dulu sebelum kamu bebas bertani."),
     (1, "normal", "Level ini kamu cukup mengisi bagian kosong (___) di kode. Pelan-pelan saja."),
     (2, "clue", "Kalau buntu, klik salah satu dari kami buat minta clue. Jatah kami masing-masing terbatas per hari, lho!"),
     (3, "senang", "Klik petak di peta juga bisa buat memasukkan nomornya ke kode. Selamat bertani!")],
    [(2, "senang", "Level 2! Sekarang giliranku punya impian: {impian}. Butuh {target}!"),
     (3, "kaget", "Waduh, besar banget. Berarti kita butuh kebun yang lebih luas."),
     (1, "normal", "Petaknya bertambah jadi 5 dan ada kandang sapi dan domba. Tapi hati-hati, tanaman layu kalau 3 hari tidak disiram."),
     (2, "mikir", "Dan kali ini tidak ada bagian kosong. Kamu menulis kodenya sendiri dari nol."),
     (3, "tawa", "Tenang, kami bertiga siap nongol kapan saja kamu butuh."),
     (1, "clue", "Ingat, klik salah satu dari kami kalau perlu clue ya.")],
    [(3, "senang", "Level terakhir! Akhirnya giliranku punya impian: {impian}, harganya {target}!"),
     (2, "kesal", "Awas, banyak bug bersembunyi di kodenya. Tugasmu sekarang memperbaiki, bukan menulis."),
     (1, "mikir", "Ada 8 petak, kandang ayam, dan tanaman yang layu dalam 2 hari kalau tidak disiram. Teliti ya."),
     (3, "tawa", "Kalau ketemu pesan error merah jangan panik. Itu bukan musuh, itu petunjuk."),
     (2, "normal", "Baca barisnya pelan-pelan. Dan kami selalu bisa kasih clue.")],
]
SELAMAT_DATANG = [
    [(1, "senang", "Selamat datang kembali! Progresmu aman, tinggal lanjut."), (3, "tawa", "Kami sudah kangen, tahu.")],
    [(2, "senang", "Eh, kamu balik! Yuk lanjut kumpulin uangnya."), (1, "normal", "Pelan-pelan saja ya.")],
]
AKHIR = [
    [(1, "senang", "Kita berhasil! Uang {target} terkumpul, {impian}-ku bisa dibeli!"),
     (3, "tawa", "Kebun tetap kebun, tapi kamu hebat juga ya."),
     (2, "senang", "Sekarang level 2: kamu menulis kode sendiri, tanpa bagian kosong."),
     (1, "clue", "Siap-siap ya.")],
    [(2, "senang", "{impian}-ku sudah terbeli! Makasih banyak!"),
     (1, "senang", "Hebat, kodemu makin rapi."),
     (3, "kaget", "Tapi level 3 beda. Kodenya sudah rusak, tugasmu memperbaiki bug."),
     (2, "tawa", "Semangat!")],
    [(3, "senang", "{impian}! Akhirnya terbeli! Terima kasih banyak!"),
     (2, "tawa", "Kamu sudah bisa membuka lahan, menanam, merawat, beternak, dan menjual pakai Python."),
     (1, "senang", "Kami bangga sama kamu. Sampai jumpa di kebun berikutnya!"),
     (3, "tawa", "Kebun ini tetap terbuka kok, main bebas lagi kapan pun.")],
]

# ------------------------------------------------------------------ gelembung spontan
REAKSI_MISI = [
    [(1, "normal", "Misi {no}: {judul}."), (3, "senang", "Kelihatannya seru. Semangat!")],
    [(2, "senang", "Misi baru: {judul}!"), (1, "mikir", "Baca uraiannya dulu ya, jangan buru-buru.")],
    [(3, "normal", "Misi {no}, {judul}. Gampang... mungkin."), (2, "kesal", "Polin, jangan menakut-nakuti.")],
]
SUKSES = [
    [(1, "senang", "Berhasil! Kodemu jalan dengan benar."), (3, "tawa", "Mantap! Bonus masuk kantong.")],
    [(2, "senang", "Keren, hasilnya benar!"), (1, "senang", "Kodenya rapi juga.")],
    [(3, "senang", "Kringg! Bonus datang."), (2, "tawa", "Tuh kan, kamu bisa.")],
    [(1, "tawa", "Satu misi lagi beres."), (3, "senang", "Aku sampai merinding saking bagusnya.")],
]
GAGAL_GOAL = [
    [(2, "mikir", "Kodenya jalan, tapi misinya belum tercapai."), (1, "normal", "{gagal}"),
     (3, "clue", "Baca lagi uraian misinya, mungkin ada yang kelewat.")],
    [(1, "mikir", "Hmm, belum pas. {gagal}"), (3, "normal", "Coba cek lagi urutan langkahnya.")],
]
ERROR = {
    "SyntaxError": [[(1, "mikir", "Itu SyntaxError di baris {baris}. Artinya ada yang salah tulis, bukan salah logika."),
                     (3, "kaget", "Biasanya kurang titik dua (:), tanda kutip, atau kurung."),
                     (1, "clue", "Cek baris yang berwarna merah di editor ya.")]],
    "Kosong": [[(2, "kesal", "Bagian ___ masih kosong! Isi dulu sebelum dijalankan."),
                (3, "tawa", "Kodenya belum selesai tapi sudah mau jalan, semangat banget.")]],
    "NameError": [[(2, "mikir", "NameError: ada nama yang belum dibuat. Mungkin salah ketik?"),
                   (1, "normal", "Python membedakan huruf besar dan kecil, lho.")]],
    "IndexError": [[(3, "kaget", "IndexError! Kamu mengambil isi list yang tidak ada."),
                    (2, "mikir", "Ingat, indeks mulai dari 0. List isi 3 berarti indeks 0 sampai 2."),
                    (3, "tawa", "Itu bug klasik, semua orang pernah kena.")]],
    "Aturan Game": [[(2, "mikir", "Kodenya jalan, tapi melanggar aturan kebun."),
                     (1, "normal", "{pesan}"),
                     (3, "senang", "Tidak apa-apa, itu bagian dari belajar!")]],
    "TypeError": [[(2, "kaget", "TypeError! Tipe datanya salah."),
                   (1, "mikir", "{pesan} Coba cek: yang kamu kasih itu angka atau teks?")]],
    "WaktuHabis": [[(3, "kaget", "Loh, programnya tidak selesai-selesai! Ada loop tanpa akhir?"),
                    (1, "mikir", "Pastikan while atau for punya batas yang jelas.")]],
    "umum": [[(1, "mikir", "Hmm, ada error: {pesan}"), (3, "normal", "Baca baris {baris} pelan-pelan, pasti ketemu.")]],
}
TAWARAN_CLUE = [(3, "kaget", "Wah, sudah {n} kali gagal nih."), (1, "normal", "Mau minta clue, atau coba sendiri dulu?")]

# ------------------------------------------------------------------ ngobrol santai
CHAT = [
    [(3, "tawa", "Kalian tahu kenapa sapi nggak pernah ketinggalan zaman?"), (2, "mikir", "Kenapa?"),
     (3, "senang", "Karena selalu rajin update susu!"), (2, "kesal", "Garing banget."), (1, "tawa", "Hehe, lumayan kok.")],
    [(1, "normal", "Tahu nggak, nama Python itu diambil dari acara komedi, bukan dari ular."),
     (3, "kaget", "Serius? Selama ini kukira dari ular sungguhan!"), (2, "senang", "Fakta bagus. Tetap hati-hati sama bug-nya ya.")],
    [(2, "normal", "Aku suka banget lihat tanaman tumbuh."), (1, "senang", "Aku juga. Apalagi kalau panennya banyak."),
     (3, "mikir", "Kalau aku sih suka bagian jualnya, hehe."), (2, "tawa", "Dasar!")],
    [(1, "mikir", "Tip: kalau kodenya panjang, pecah jadi fungsi pakai def."), (3, "normal", "Biar rapi dan tidak mengulang-ulang."),
     (2, "senang", "Betul! Seperti rawat() di level 3.")],
    [(3, "kaget", "Tadi malam aku mimpi dikejar bug segede kerbau."), (2, "tawa", "Pantas kamu jago debug."),
     (1, "tawa", "Semoga bug-nya nggak ikut ke sini.")],
    [(2, "mikir", "Menurutku for itu perintah paling berguna buat bertani."), (1, "normal", "Betul, satu perintah bisa menyiram semua petak."),
     (3, "senang", "Aku lebih suka while, lebih dramatis.")],
    [(3, "senang", "Kapan ya {impian} bisa terbeli..."), (2, "normal", "Sabar. Targetnya {target}, sekarang baru {uang}."),
     (1, "senang", "Sedikit-sedikit, lama-lama jadi bukit.")],
    [(2, "kesal", "Polin, kemarin kamu menyuruh sapi baca kode ya?"), (3, "tawa", "Habisnya dia ngelihatin layarku terus."),
     (1, "normal", "Sudah, sudah. Fokus bertani.")],
    [(1, "normal", "Menurut kalian, tanaman paling untung yang mana?"), (3, "mikir", "Yang cepat panen dong."),
     (2, "clue", "Hitung dulu untung per hari, baru pilih. Itu gunanya Python!")],
]
TIPS = [
    (1, "mikir", "Tip: pupuk(petak) membuat hasil panen 1,5 kali lipat. Lumayan, kan?"),
    (2, "clue", "Tip: pakai daftar_petak() supaya kodenya tidak perlu ditulis satu-satu."),
    (3, "tawa", "Tip: tombol Fungsi di panel kode bisa menyisipkan contoh perintah, lho."),
    (1, "normal", "Tip: tanaman cuma tumbuh pada hari ia disiram. Jangan lupa siram!"),
    (2, "mikir", "Tip: cek_petak(p) bisa dipakai di if, misalnya kalau statusnya 'siap'."),
    (3, "senang", "Tip: klik petak di peta, nomornya langsung masuk ke editor."),
    (1, "clue", "Tip: tombol x2 dan x3 di kanan atas mempercepat animasi."),
]
REAKSI_TIP = [(2, "senang", "Betul tuh!"), (3, "tawa", "Catat, catat!"), (1, "senang", "Semoga membantu ya."), (2, "tawa", "Kamu pasti bisa.")]

# ------------------------------------------------------------------ pemicu kejadian
PEMICU = {
    "siap": [(1, "senang", "Lihat, ada tanaman yang sudah siap panen!"), (3, "clue", "Panggil panen() sebelum aku makan duluan.")],
    "layu": [(2, "kaget", "Ada tanaman yang layu! Pasti lupa disiram."),
             (1, "mikir", "Siram tiap hari pakai for, supaya semua petak kebagian.")],
    "uang25": [(3, "senang", "Seperempat jalan! Baru {uang} dari {target}."), (2, "senang", "Terus semangat!")],
    "uang50": [(1, "senang", "Sudah separuh jalan menuju {impian}!"), (3, "tawa", "Aku sudah kebayang naik itu...")],
    "uang75": [(2, "senang", "Tinggal sedikit lagi, tinggal {uang} dari {target}!"), (1, "normal", "Jangan kendor ya.")],
    "kandang": [(3, "senang", "Kandang baru! Aku mau kasih nama semua hewannya."),
                (1, "tawa", "Jangan lupa beri makan tiap hari, ya.")],
    "jual": [(3, "senang", "Kringg! Uang masuk."), (2, "tawa", "Pasar ramai hari ini.")],
    "pupuk": [(1, "senang", "Pupuk membuat hasil panen 1,5 kali lipat. Bagus!"), (2, "normal", "Tapi hitung dulu, biayanya juga ada.")],
}


# ------------------------------------------------------------------ clue
def baris_clue(h, teks, sisa, rng):
    """Obrolan saat host h memberi clue."""
    if h == 1:
        awal = [(1, "mikir", rng.choice(["Hmm... coba pikirkan ini ya.", "Pelan-pelan, ini petunjuk halus dariku."]))]
    elif h == 2:
        awal = [(2, "clue", rng.choice(["Oke, aku bantu lebih jelas.", "Dengar baik-baik ya, ini langkahnya."]))]
    else:
        awal = [(3, "tawa", rng.choice(["Nih, kukasih hampir jawabannya.", "Psst, jangan bilang-bilang yang lain ya."]))]
    lines = susun(awal)
    lines.append(dict(host=h, eks="clue", teks="Clue: " + teks, pilihan=None))
    o = lain(h, rng)
    reaksi = {1: [(2, "kesal", "Hmm, itu hampir jawaban. Biarkan dia mikir sedikit dong."), (3, "tawa", "Mikir itu olahraga otak.")],
              2: [(1, "senang", "Penjelasan yang bagus."), (3, "senang", "Kalau masih bingung, sini aku bantu.")],
              3: [(2, "kesal", "Polin! Jangan langsung spoiler jawabannya."), (1, "tawa", "Sudahlah, setidaknya dia terbantu.")]}[h]
    lines += susun([reaksi[0] if o == reaksi[0][0] else reaksi[1]])
    if sisa == 0:
        lines += susun([(h, "kaget", "Itu clue terakhirku hari ini, ya.")])
    return lines


def baris_clue_habis(h, rng):
    o = lain(h, rng)
    return susun([(h, "kaget", "Aduh, jatah clue-ku hari ini sudah habis."),
                  (o, "senang", rng.choice(["Tanya aku saja kalau begitu!", "Jatahku masih ada, sini."]))])


def baris_menu_host(h):
    sapa = {1: "Ada yang bisa kubantu?", 2: "Hai! Perlu sesuatu?", 3: "Yo! Mau apa nih?"}[h]
    return susun([(h, "senang", sapa)])
