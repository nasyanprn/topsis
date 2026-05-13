"""
TOPSIS - Technique for Order of Preference by Similarity to Ideal Solution
Sistem Penunjang Keputusan (SPK)

Langkah-langkah TOPSIS:
1. Normalisasi matriks keputusan
2. Normalisasi terbobot
3. Tentukan solusi ideal positif (A+) dan negatif (A-)
4. Hitung jarak ke solusi ideal
5. Hitung nilai preferensi (skor kedekatan)
6. Peringkatkan alternatif
"""

import math


# ─────────────────────────────────────────────
# FUNGSI INTI TOPSIS
# ─────────────────────────────────────────────

def normalisasi_matriks(matriks):
    """Langkah 1: Normalisasi matriks keputusan (metode vektor)."""
    n_alt = len(matriks)
    n_krit = len(matriks[0])
    hasil = [[0.0] * n_krit for _ in range(n_alt)]

    for j in range(n_krit):
        penyebut = math.sqrt(sum(matriks[i][j] ** 2 for i in range(n_alt)))
        for i in range(n_alt):
            hasil[i][j] = matriks[i][j] / penyebut if penyebut != 0 else 0.0

    return hasil


def normalisasi_terbobot(matriks_norm, bobot):
    """Langkah 2: Kalikan matriks ternormalisasi dengan bobot."""
    n_alt = len(matriks_norm)
    n_krit = len(matriks_norm[0])
    return [
        [matriks_norm[i][j] * bobot[j] for j in range(n_krit)]
        for i in range(n_alt)
    ]


def solusi_ideal(matriks_bobot, tipe_kriteria):
    """
    Langkah 3: Tentukan solusi ideal positif (A+) dan negatif (A-).
    tipe_kriteria: list berisi 'benefit' atau 'cost' untuk setiap kriteria
    """
    n_krit = len(matriks_bobot[0])
    a_plus = []
    a_minus = []

    for j in range(n_krit):
        kolom = [matriks_bobot[i][j] for i in range(len(matriks_bobot))]
        if tipe_kriteria[j].lower() == 'benefit':
            a_plus.append(max(kolom))
            a_minus.append(min(kolom))
        else:  # cost
            a_plus.append(min(kolom))
            a_minus.append(max(kolom))

    return a_plus, a_minus


def hitung_jarak(matriks_bobot, a_plus, a_minus):
    """Langkah 4: Hitung jarak Euclidean ke solusi ideal."""
    n_alt = len(matriks_bobot)
    n_krit = len(matriks_bobot[0])

    d_plus = []
    d_minus = []

    for i in range(n_alt):
        dp = math.sqrt(sum((matriks_bobot[i][j] - a_plus[j]) ** 2 for j in range(n_krit)))
        dm = math.sqrt(sum((matriks_bobot[i][j] - a_minus[j]) ** 2 for j in range(n_krit)))
        d_plus.append(dp)
        d_minus.append(dm)

    return d_plus, d_minus


def hitung_skor(d_plus, d_minus):
    """Langkah 5: Hitung nilai preferensi (skor kedekatan relatif)."""
    skor = []
    for i in range(len(d_plus)):
        total = d_plus[i] + d_minus[i]
        skor.append(d_minus[i] / total if total != 0 else 0.0)
    return skor


def topsis(matriks, bobot, tipe_kriteria, nama_alternatif=None, nama_kriteria=None):
    """
    Fungsi utama TOPSIS.

    Parameter:
    - matriks        : list 2D [n_alternatif x n_kriteria]
    - bobot          : list bobot setiap kriteria (harus berjumlah 1)
    - tipe_kriteria  : list 'benefit' atau 'cost' per kriteria
    - nama_alternatif: list nama alternatif (opsional)
    - nama_kriteria  : list nama kriteria (opsional)

    Return: dict berisi semua langkah dan hasil akhir
    """
    n_alt = len(matriks)
    n_krit = len(matriks[0])

    if nama_alternatif is None:
        nama_alternatif = [f"A{i+1}" for i in range(n_alt)]
    if nama_kriteria is None:
        nama_kriteria = [f"C{j+1}" for j in range(n_krit)]

    # Normalisasi bobot jika belum
    total_bobot = sum(bobot)
    bobot_norm = [b / total_bobot for b in bobot]

    # Langkah-langkah
    r = normalisasi_matriks(matriks)
    v = normalisasi_terbobot(r, bobot_norm)
    a_plus, a_minus = solusi_ideal(v, tipe_kriteria)
    d_plus, d_minus = hitung_jarak(v, a_plus, a_minus)
    skor = hitung_skor(d_plus, d_minus)

    # Peringkat
    urutan = sorted(range(n_alt), key=lambda i: skor[i], reverse=True)
    peringkat = [0] * n_alt
    for rank, idx in enumerate(urutan):
        peringkat[idx] = rank + 1

    return {
        "nama_alternatif"   : nama_alternatif,
        "nama_kriteria"     : nama_kriteria,
        "bobot"             : bobot_norm,
        "tipe_kriteria"     : tipe_kriteria,
        "matriks_awal"      : matriks,
        "matriks_norm"      : r,
        "matriks_bobot"     : v,
        "solusi_ideal_plus" : a_plus,
        "solusi_ideal_minus": a_minus,
        "jarak_plus"        : d_plus,
        "jarak_minus"       : d_minus,
        "skor"              : skor,
        "peringkat"         : peringkat,
        "urutan_terbaik"    : [nama_alternatif[i] for i in urutan],
    }


# ─────────────────────────────────────────────
# FUNGSI TAMPILAN
# ─────────────────────────────────────────────

def cetak_matriks(judul, matriks, baris_label, kolom_label, lebar=10):
    print(f"\n{'='*60}")
    print(f"  {judul}")
    print(f"{'='*60}")
    header = f"{'':12}" + "".join(f"{k:>{lebar}}" for k in kolom_label)
    print(header)
    print("-" * len(header))
    for label, baris in zip(baris_label, matriks):
        nilai = "".join(f"{v:>{lebar}.4f}" for v in baris)
        print(f"  {label:<10}{nilai}")


def cetak_vektor(judul, label, nilai, lebar=10):
    print(f"\n{'='*60}")
    print(f"  {judul}")
    print(f"{'='*60}")
    for l, v in zip(label, nilai):
        print(f"  {l:<12}: {v:.6f}")


def cetak_hasil(hasil):
    alt  = hasil["nama_alternatif"]
    krit = hasil["nama_kriteria"]

    cetak_matriks("LANGKAH 1 – Matriks Keputusan Awal",
                  hasil["matriks_awal"], alt, krit)

    cetak_matriks("LANGKAH 2 – Matriks Ternormalisasi (R)",
                  hasil["matriks_norm"], alt, krit)

    cetak_matriks("LANGKAH 3 – Matriks Ternormalisasi Terbobot (V)",
                  hasil["matriks_bobot"], alt, krit)

    print(f"\n{'='*60}")
    print("  LANGKAH 4 – Solusi Ideal")
    print(f"{'='*60}")
    print(f"  {'Kriteria':<12}" + "".join(f"{k:>10}" for k in krit))
    print(f"  {'A+ (Positif)':<12}" + "".join(f"{v:>10.4f}" for v in hasil["solusi_ideal_plus"]))
    print(f"  {'A- (Negatif)':<12}" + "".join(f"{v:>10.4f}" for v in hasil["solusi_ideal_minus"]))

    print(f"\n{'='*60}")
    print("  LANGKAH 5 – Jarak ke Solusi Ideal")
    print(f"{'='*60}")
    print(f"  {'Alternatif':<14} {'D+ (ke A+)':>12} {'D- (ke A-)':>12}")
    print(f"  {'-'*40}")
    for i, a in enumerate(alt):
        print(f"  {a:<14} {hasil['jarak_plus'][i]:>12.6f} {hasil['jarak_minus'][i]:>12.6f}")

    print(f"\n{'='*60}")
    print("  LANGKAH 6 – Skor Preferensi & Peringkat")
    print(f"{'='*60}")
    print(f"  {'Alternatif':<14} {'Skor (Ci)':>12} {'Peringkat':>10}")
    print(f"  {'-'*38}")
    for i, a in enumerate(alt):
        print(f"  {a:<14} {hasil['skor'][i]:>12.6f} {hasil['peringkat'][i]:>10}")

    print(f"\n{'='*60}")
    print("  HASIL AKHIR – Urutan Rekomendasi")
    print(f"{'='*60}")
    for rank, nama in enumerate(hasil["urutan_terbaik"], 1):
        idx = alt.index(nama)
        bintang = " ◄ TERBAIK" if rank == 1 else ""
        print(f"  Peringkat {rank}: {nama}  (Skor: {hasil['skor'][idx]:.6f}){bintang}")
    print(f"{'='*60}\n")


# ─────────────────────────────────────────────
# CONTOH KASUS: Pemilihan Laptop
# ─────────────────────────────────────────────

if __name__ == "__main__":

    print("\n" + "█"*60)
    print("  TOPSIS – Sistem Penunjang Keputusan")
    print("  Kasus: Pemilihan Laptop Terbaik")
    print("█"*60)

    # Alternatif: 5 merek laptop
    alternatif = ["Laptop A", "Laptop B", "Laptop C", "Laptop D", "Laptop E"]

    # Kriteria
    kriteria = ["Harga (jt)", "RAM (GB)", "Storage (GB)", "Baterai (jam)", "Skor CPU"]

    # Matriks keputusan [alternatif x kriteria]
    matriks = [
        #  Harga  RAM   Storage  Baterai  CPU
        [  8.5,   8,    512,     8,       85  ],   # Laptop A
        [ 12.0,  16,    512,    10,       92  ],   # Laptop B
        [  6.0,   4,    256,     7,       70  ],   # Laptop C
        [ 15.0,  16,   1024,    12,       95  ],   # Laptop D
        [ 10.0,   8,    512,     9,       88  ],   # Laptop E
    ]

    # Bobot kriteria (total tidak harus 1, akan dinormalisasi otomatis)
    bobot = [0.25, 0.20, 0.20, 0.15, 0.20]

    # Tipe kriteria
    # benefit = semakin besar semakin baik
    # cost    = semakin kecil semakin baik
    tipe = ["cost", "benefit", "benefit", "benefit", "benefit"]

    # Jalankan TOPSIS
    hasil = topsis(matriks, bobot, tipe, alternatif, kriteria)

    # Tampilkan hasil
    cetak_hasil(hasil)


# ─────────────────────────────────────────────
# CONTOH PENGGUNAAN DENGAN DATA SENDIRI
# ─────────────────────────────────────────────

def contoh_karyawan():
    """Contoh kedua: Pemilihan Karyawan Terbaik."""

    print("\n" + "█"*60)
    print("  TOPSIS – Kasus: Pemilihan Karyawan Terbaik")
    print("█"*60)

    alternatif = ["Budi", "Siti", "Ahmad", "Rina"]
    kriteria   = ["Pendidikan", "Pengalaman (th)", "Nilai Tes", "Komunikasi"]
    matriks    = [
        [4, 3, 80, 85],
        [3, 5, 75, 90],
        [4, 2, 90, 80],
        [3, 4, 85, 95],
    ]
    bobot = [0.30, 0.25, 0.25, 0.20]
    tipe  = ["benefit", "benefit", "benefit", "benefit"]

    hasil = topsis(matriks, bobot, tipe, alternatif, kriteria)
    cetak_hasil(hasil)


