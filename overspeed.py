"""Model overspeed turbin uap saat load rejection.

Dipakai oleh notebook `simulasi_tesis.ipynb` (kodenya disalin di sel "Kode model")
dan dapat diimpor langsung jika repo dijalankan di komputer sendiri.

Semua besaran dalam per unit (pu): putaran 1 = putaran nominal, daya 1 = daya nominal.
Waktu dalam detik.
"""
import numpy as np

RPM_NOMINAL = 3000
SETTING_TRIP = 110     # % nominal, setting trip overspeed elektrik
BATAS_AMAN = 120       # % nominal, batas putaran aman (API 612) selama batas pabrikan belum ada


# ---------------------------------------------------------------- model dinamik
def katup(t, Td, Tv):
    """Bukaan katup (1 = terbuka penuh). t dihitung dari perintah trip."""
    if t < Td:
        return 1.0
    if Tv <= 0:
        return 0.0
    return max(0.0, 1.0 - (t - Td) / Tv)


def simulasi(L, H, Td, Tv, tau, skenario="t0", trip=SETTING_TRIP, t_akhir=None, dt=1e-3):
    """Menyelesaikan persamaan gerak rotor dan daya uap dengan Runge-Kutta orde 4.

    skenario "t0"  : perintah trip keluar saat generator lepas (t = 0).
    skenario "110" : DEH dan OPC dianggap gagal; perintah trip baru keluar saat
                     putaran mencapai setting trip (default 110%).
    Hasil: dict berisi waktu, putaran (pu), daya uap (pu), bukaan katup, dan waktu trip.
    """
    w_trip = trip / 100
    t_trip = 0.0 if skenario == "t0" else None
    if t_akhir is None:
        t_pra = 0.0 if skenario == "t0" else H * (w_trip**2 - 1) / L
        t_akhir = t_pra + Td + Tv + 10 * tau + 1.0

    def bukaan(t):
        return 1.0 if t_trip is None else katup(t - t_trip, Td, Tv)

    def f(t, w, P):
        return P / (2 * H * w), (L * bukaan(t) - P) / tau

    n = int(round(t_akhir / dt)) + 1
    T = np.empty(n); Wr = np.empty(n); Pr = np.empty(n); Vr = np.empty(n)
    t, w, P = 0.0, 1.0, L
    for i in range(n):
        if t_trip is None and w >= w_trip:
            t_trip = t
        T[i], Wr[i], Pr[i], Vr[i] = t, w, P, bukaan(t)
        a = f(t, w, P)
        b = f(t + dt / 2, w + dt / 2 * a[0], P + dt / 2 * a[1])
        c = f(t + dt / 2, w + dt / 2 * b[0], P + dt / 2 * b[1])
        d = f(t + dt, w + dt * c[0], P + dt * c[1])
        w += dt / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0])
        P += dt / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1])
        t += dt
    return {"t": T, "omega": Wr, "Pm": Pr, "bukaan": Vr, "t_trip": t_trip}


# ---------------------------------------------------------------- metode energi
def energi_pra_trip(H, skenario="t0", trip=SETTING_TRIP):
    """Energi kinetik tambahan (pu·s) yang sudah masuk sebelum perintah trip."""
    return 0.0 if skenario == "t0" else H * ((trip / 100) ** 2 - 1)


def puncak_rumus(L, H, Td, Tv, tau, skenario="t0", trip=SETTING_TRIP):
    """Putaran puncak (pu) dari keseimbangan energi, setara metode energi ASME PTC 20.2:
    energi pra-trip + energi selama Td (penuh) + selama Tv (setengah) + uap terperangkap."""
    E = energi_pra_trip(H, skenario, trip) + L * (Td + Tv / 2 + tau)
    return np.sqrt(1 + E / H)


def pst(L, H, batas=BATAS_AMAN):
    """Process safety time: waktu dari generator lepas sampai putaran mencapai batas
    jika katup tidak menutup sama sekali (Persamaan 2.3 di Bab 2)."""
    return H * ((batas / 100) ** 2 - 1) / L


def ruang_energi(L, H, tau, batas=BATAS_AMAN, skenario="t0", trip=SETTING_TRIP):
    """Nilai maksimum Td + Tv/2 (detik) agar putaran puncak tepat di batas."""
    return (H * ((batas / 100) ** 2 - 1) - energi_pra_trip(H, skenario, trip)) / L - tau


def tv_maks(L, H, Td, tau, **kw):
    """Waktu tutup katup maksimum untuk Td tertentu (negatif = tidak mungkin)."""
    return 2 * (ruang_energi(L, H, tau, **kw) - Td)


def td_maks(L, H, Tv, tau, **kw):
    """Waktu tunda maksimum untuk Tv tertentu (negatif = tidak mungkin)."""
    return ruang_energi(L, H, tau, **kw) - Tv / 2


def waktu_respons_diizinkan(L, H, Td, Tv, tau, batas=BATAS_AMAN, skenario="t0",
                            trip=SETTING_TRIP, numerik=False, tol=1e-4):
    """Back-calculation: Td dan Tv diperbesar dengan faktor yang sama (proporsi Td:Tv
    dipertahankan) sampai putaran puncak tepat menyentuh batas.
    Hasil: (faktor k, Td_izin, Tv_izin, Td_izin + Tv_izin).
    numerik=True memakai simulasi dinamik + bisection (cara di Bab 3);
    numerik=False memakai rumus tertutup (untuk cek silang dan Monte Carlo)."""
    if not numerik:
        k = ruang_energi(L, H, tau, batas, skenario, trip) / (Td + Tv / 2)
    else:
        def lewat(k):
            r = simulasi(L, H, k * Td, k * Tv, tau, skenario, trip)
            return r["omega"].max() * 100 > batas
        lo, hi = 0.0, 1.0
        while not lewat(hi) and hi < 64:
            hi *= 2
        if lewat(0.0):
            return 0.0, 0.0, 0.0, 0.0
        while hi - lo > tol:
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if lewat(mid) else (mid, hi)
        k = (lo + hi) / 2
    k = max(k, 0.0)
    return k, k * Td, k * Tv, k * (Td + Tv)


# ---------------------------------------------------------------- Monte Carlo
def monte_carlo(N=100_000, L=1.0, skenario="t0", p_lambat=0.0, seed=42,
                td_tetap=0.08, soe=(0.05, 0.25, 0.40), Tv_rata=0.5, Tv_sd=0.10,
                H_rentang=(3.0, 4.5), tau_rentang=(0.2, 0.5), batas=BATAS_AMAN):
    """Mengambil sampel parameter acak dan menghitung putaran puncak serta
    waktu respons yang diizinkan untuk setiap sampel.

    Td = bagian tetap (sensor, logika, relai, hidrolik) + bagian SOE (sebaran segitiga
    min, modus, maks dari rekaman SOE). Tv = normal(Tv_rata, Tv_sd x Tv_rata); dengan
    peluang p_lambat katup dianggap lambat (Tv uniform 1-5 s)."""
    rng = np.random.default_rng(seed)
    H = rng.uniform(*H_rentang, N)
    tau = rng.uniform(*tau_rentang, N)
    Td = td_tetap + rng.triangular(*soe, N)
    Tv = np.clip(rng.normal(Tv_rata, Tv_sd * Tv_rata, N), 0.05, None)
    lambat = rng.random(N) < p_lambat
    Tv[lambat] = rng.uniform(1.0, 5.0, lambat.sum())
    pk = 100 * puncak_rumus(L, H, Td, Tv, tau, skenario)
    izin = np.clip(ruang_energi(L, H, tau, batas, skenario) / (Td + Tv / 2), 0, None) * (Td + Tv)
    return {"H": H, "tau": tau, "Td": Td, "Tv": Tv, "lambat": lambat,
            "puncak_persen": pk, "respons_izin": izin, "respons_nyata": Td + Tv}


def peluang(x, batas):
    """Peluang x > batas dengan selang kepercayaan 95% (pendekatan Wilson)."""
    n = len(x); p = float(np.mean(x > batas)); z = 1.96
    pusat = (p + z * z / (2 * n)) / (1 + z * z / n)
    lebar = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, max(0.0, pusat - lebar), min(1.0, pusat + lebar)
