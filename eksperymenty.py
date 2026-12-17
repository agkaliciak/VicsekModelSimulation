"""Odtworzenie Fig. 1-3. Użycie: python eksperymenty.py [szybki|sredni|pelny]
Wyniki punktów są zapisywane w dane_<tryb>.json, więc obliczenia można przerwać i wznowić."""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
from vicsek import Vicsek

TRYBY = {  # kroki na rozgrzanie, kroki uśredniania, liczba powtórzeń
    "szybki": (600, 600, 1), "sredni": (3000, 3000, 2), "pelny": (10000, 20000, 5)}
UKLADY = [(40, 3.1, "s"), (100, 5, "+"), (400, 10, "x"), (4000, 31.6, "^"), (10000, 50, "D")]
ETY = sorted(set(np.round(np.r_[np.arange(0.1, 5.01, 0.3), np.arange(2.0, 3.01, 0.2)], 2)))
RHO = [.1, .2, .4, .6, .8, 1.2, 1.4, 1.6, 1.8, 2, 2.4, 2.8, 3.2, 4.8, 6.4, 8, 10]

def punkt(zad):
    N, L, eta, rozgrzanie, pomiar, powt = zad
    wyn = []
    for p in range(powt):
        m = Vicsek(N, L, eta, seed=1000 * p + N)
        for _ in range(rozgrzanie):
            m.krok()
        suma = 0.0
        for _ in range(pomiar):
            m.krok()
            suma += m.va()
        wyn.append(suma / pomiar)
    return f"{N}_{L}_{eta}", float(np.mean(wyn))

def licz(tryb, limit=None):
    plik = f"dane_{tryb}.json"
    dane = json.load(open(plik)) if os.path.exists(plik) else {}
    zad = [(N, L, float(e), *TRYBY[tryb]) for N, L, _ in UKLADY for e in ETY]
    zad += [(int(round(r * 400)), 20, 2.0, *TRYBY[tryb]) for r in RHO]
    zad = sorted((z for z in zad if f"{z[0]}_{z[1]}_{z[2]}" not in dane), key=lambda z: z[0])
    start = time.time()
    with Pool() as pool:
        for i, (k, va) in enumerate(pool.imap_unordered(punkt, zad), 1):
            dane[k] = va
            json.dump(dane, open(plik, "w"))
            print(f"\r{i}/{len(zad)}", end="", flush=True)
            if limit and time.time() - start > limit:
                sys.exit(f"\nprzerwano po limicie, zostało {len(zad) - i}")
    return dane

def prosta(x, va, xc_siatka, znak):
    """Szuka punktu krytycznego, dla którego wykres log-log jest najprostszy.
    znak=+1: (xc-x)/xc (szum); znak=-1: (x-xc)/xc (gęstość)."""
    naj = None
    for xc in xc_siatka:
        t = znak * (xc - x) / xc
        if np.any(t <= 0):
            continue
        a, b = np.polyfit(np.log(t), np.log(va), 1)
        blad = np.mean((np.log(va) - a * np.log(t) - b) ** 2) / np.var(np.log(va))
        if naj is None or blad < naj[0]:
            naj = (blad, xc, a, b)
    return naj[1:]

def os_log(ax, xt, yt):
    ax.set(xscale="log", yscale="log")
    for os_, t in ((ax.xaxis, xt), (ax.yaxis, yt)):
        os_.set_major_locator(FixedLocator(t))
        os_.set_major_formatter(FixedFormatter([f"{v:g}" for v in t]))
        os_.set_minor_locator(NullLocator())

def zapisz(fig, nazwa):
    fig.tight_layout()
    fig.savefig(nazwa, dpi=200)
    plt.close(fig)

def litera(ax, s, x, y):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=14)

def fig1():
    fig, osie = plt.subplots(2, 2, figsize=(8, 8))
    for ax, s, L, eta, T in zip(osie.flat, "abcd", (7, 25, 7, 5), (2.0, 0.1, 2.0, 0.1),
                                (0, 500, 500, 500)):
        m = Vicsek(300, L, eta, seed=1)
        hist = [m.x.copy()]
        for _ in range(T):
            m.krok()
            hist = (hist + [m.x.copy()])[-21:]
        h = np.array(hist)
        for i in range(m.N):
            tor = h[:, i].copy()
            tor[1:][(np.abs(np.diff(tor, axis=0)) > L / 2).any(axis=1)] = np.nan
            ax.plot(*tor.T, "k", lw=0.6)
        ax.quiver(*m.x.T, np.cos(m.th), np.sin(m.th), scale=40, width=0.003,
                  headwidth=5, pivot="mid")
        ax.set(xlim=(0, L), ylim=(0, L), aspect="equal", xticks=[], yticks=[])
        litera(ax, f"({s})", -0.07, 0.95)
    zapisz(fig, "fig1.png")

def wykresy(dane):
    plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm",
                         "xtick.direction": "in", "ytick.direction": "in"})
    fa, a = plt.subplots(figsize=(5, 4.3))
    f3, b = plt.subplots(figsize=(5, 4.3))
    wszystkie_x, wszystkie_y = [], []
    for N, L, znak in UKLADY:
        e = np.array(ETY, float)
        va = np.array([dane[f"{N}_{L}_{float(k)}"] for k in ETY])
        styl = dict(marker=znak, ls="", color="k", mfc="none", ms=5, label=f"N={N}")
        a.plot(e, va, **styl)
        okno = (va > 0.3) & (va < 0.85)
        ec, _, _ = prosta(e[okno], va[okno], np.arange(e[okno].max() + 0.05, 6.0, 0.02), 1)
        t = (ec - e) / ec
        b.plot(t[t > 0.01], va[t > 0.01], **styl)
        if N >= 400:
            wszystkie_x += list(t[okno])
            wszystkie_y += list(va[okno])
        print(f"N={N}: eta_c(L)={ec:.2f}")
    beta, c = np.polyfit(np.log(wszystkie_x), np.log(wszystkie_y), 1)
    xx = np.array([0.02, 1])
    b.plot(xx, np.exp(c) * xx ** beta, "k", lw=0.8)
    a.set(xlim=(0, 5), ylim=(0, 1.02), xlabel=r"$\eta$")
    a.set_ylabel(r"$v_a$", rotation=0, fontsize=13)
    a.legend(frameon=False)
    litera(a, "(a)", 0.08, 0.1)
    os_log(b, [0.01, 0.03, 0.1, 0.3, 1], [0.2, 0.5, 1.0])
    b.set(xlim=(0.01, 1), ylim=(0.15, 1.1), xlabel=r"$(\eta_c(L)-\eta)/\eta_c(L)$")
    b.set_ylabel(r"$v_a$", rotation=0, fontsize=13)
    b.legend(frameon=False)
    b.text(0.55, 0.22, f"slope = {beta:.2f}", transform=b.transAxes)
    litera(b, "(a)", 0.88, 0.08)
    zapisz(fa, "fig2a.png")
    zapisz(f3, "fig3a.png")

    r = np.array(RHO)
    va = np.array([dane[f"{int(round(k * 400))}_20_2.0"] for k in RHO])
    okno = (va > 0.2) & (va < 0.75)
    rc, delta, c = prosta(r[okno], va[okno], np.arange(0.05, r[okno].min(), 0.01), -1)
    print(f"rho_c(L)={rc:.2f}, beta={beta:.2f}, delta={delta:.2f}")
    for log, nazwa in ((False, "fig2b.png"), (True, "fig3b.png")):
        fig, ax = plt.subplots(figsize=(5, 4.3))
        t = (r - rc) / rc
        xx = np.linspace(rc * 1.001, 10, 500)
        if log:
            ax.plot(t[t > 0.1], va[t > 0.1], "ks", mfc="none", ms=5)
            u = np.array([0.1, t.max()])
            ax.plot(u, np.exp(c) * u ** delta, "k", lw=0.8)
            os_log(ax, [0.1, 0.3, 1, 3], [0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
            ax.set(ylim=(0.2, 0.9), xlabel=r"$(\varrho-\varrho_c(L))/\varrho_c(L)$")
            ax.text(0.08, 0.7, f"slope = {delta:.2f}", transform=ax.transAxes)
        else:
            ax.plot(r, va, "ks", mfc="none", ms=5)
            ax.plot(xx, np.exp(c) * ((xx - rc) / rc) ** delta, "k", lw=0.8)
            ax.set(xlim=(0, 10), ylim=(0, 0.8), xlabel=r"$\varrho$")
        ax.set_ylabel(r"$v_a$", rotation=0, fontsize=13)
        litera(ax, "(b)", 0.85 if log else 0.05, 0.08 if log else 0.92)
        zapisz(fig, nazwa)

if __name__ == "__main__":
    tryb = sys.argv[1] if len(sys.argv) > 1 else "szybki"
    dane = licz(tryb, float(sys.argv[2]) if len(sys.argv) > 2 else None)
    fig1()
    wykresy(dane)