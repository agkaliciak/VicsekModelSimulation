"""Wykresy przejścia chaos -> porządek na podstawie zapisanych wyników.
Użycie: python wykresy_porzadek.py [plik.json]
Skrypt niczego nie symuluje, tylko czyta dane."""
import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

ETA_GESTOSC, L_GESTOSC = 2.0, 20.0   # seria, w której zmieniana jest gęstość


def wczytaj():
    kandydaci = sys.argv[1:] or ["dane_szybki.json", "dane_sredni.json"]
    for plik in kandydaci:
        if os.path.exists(plik):
            with open(plik) as f:
                print("Czytam:", plik)
                return json.load(f)
    sys.exit("Brak pliku z danymi: " + ", ".join(kandydaci))


def podziel(dane):
    """Klucze mają postać 'N_L_eta'. Zwraca serie dla szumu i dla gęstości."""
    szum, gestosc = {}, []
    for klucz, va in dane.items():
        N, L, eta = map(float, klucz.split("_"))
        if L == L_GESTOSC and eta == ETA_GESTOSC:
            gestosc.append((N / L**2, va))
        else:
            szum.setdefault((int(N), L), []).append((eta, va))
    szum = {k: np.array(sorted(v)).T for k, v in sorted(szum.items())}
    return szum, np.array(sorted(gestosc)).T


def najszybsza_zmiana(x, y, punkty=21):
    """Nachylenie na równej siatce (mniej wrażliwe na szum w danych)."""
    siatka = np.linspace(x.min(), x.max(), punkty)
    nachylenie = np.abs(np.gradient(np.interp(siatka, x, y), siatka))
    return siatka, nachylenie, siatka[np.argmax(nachylenie)]


def opisz(ax, tytul, xlabel, ylabel=r"uporządkowanie $v_a$"):
    ax.set(title=tytul, xlabel=xlabel, ylabel=ylabel)
    ax.grid(alpha=0.3)


def zapisz(fig, nazwa):
    fig.tight_layout()
    fig.savefig(nazwa, dpi=200)
    print("Zapisano:", nazwa)


def wykres_szum(szum):
    fig, ax = plt.subplots(figsize=(8, 5))
    for (N, L), (eta, va) in szum.items():
        ax.plot(eta, va, "o-", ms=4, label=f"N={N}, L={L:g}")
    ax.set_ylim(0, 1.05)
    ax.text(0.15, 0.08, "PORZĄDEK\n(mały szum)", color="green")
    ax.text(0.97, 0.45, "CHAOS\n(duży szum)", color="firebrick",
            ha="right", transform=ax.transAxes)
    opisz(ax, "Jak losowość wpływa na uporządkowanie ruchu", r"szum $\eta$")
    ax.legend()
    zapisz(fig, "wplyw_szumu.png")


def wykres_gestosc(rho, va):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(rho, va, "o-", color="navy")
    ax.set_ylim(0, 1.05)
    opisz(ax, rf"Wpływ gęstości cząstek ($\eta$={ETA_GESTOSC:g}, L={L_GESTOSC:g})",
          r"gęstość $\rho = N/L^2$")
    zapisz(fig, "wplyw_gestosci.png")


def wykres_przejscie(szum, rho, va_rho):
    fig, osie = plt.subplots(2, 2, figsize=(12, 8), sharex="col")
    serie = []
    if szum:
        (N, L), (eta, va) = max(szum.items(), key=lambda s: (len(s[1][0]) >= 10, s[0][0]))
        serie.append((0, eta, va, r"szum $\eta$", f"N={N}, L={L:g}"))
    if len(rho) > 2:
        serie.append((1, rho, va_rho, r"gęstość $\rho$", rf"$\eta$={ETA_GESTOSC:g}"))

    for kol, x, y, nazwa, opis in serie:
        siatka, nachylenie, xc = najszybsza_zmiana(x, y)
        gora, dol = osie[0, kol], osie[1, kol]
        gora.plot(x, y, "o-", color="navy")
        dol.plot(siatka, nachylenie, color="darkorange")
        for ax in (gora, dol):
            ax.axvline(xc, color="red", ls="--", label=f"przejście ≈ {xc:.2f}")
        # dla szumu porządek jest po lewej, dla gęstości po prawej
        lewy, prawy = ("green", "red") if kol == 0 else ("red", "green")
        gora.axvspan(x.min(), xc, color=lewy, alpha=0.08)
        gora.axvspan(xc, x.max(), color=prawy, alpha=0.08)
        opisz(gora, f"Od chaosu do porządku ({opis})", "")
        opisz(dol, "Tempo zmiany uporządkowania", nazwa, r"$|\Delta v_a / \Delta x|$")
        gora.legend()
    zapisz(fig, "przejscie.png")


if __name__ == "__main__":
    szum, gestosc = podziel(wczytaj())
    rho, va_rho = gestosc if gestosc.size else (np.array([]), np.array([]))
    if szum:
        wykres_szum(szum)
    if rho.size:
        wykres_gestosc(rho, va_rho)
    wykres_przejscie(szum, rho, va_rho)
    plt.show()