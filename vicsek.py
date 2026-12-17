"""Model Vicseka (Vicsek et al., PRL 75, 1226, 1995). Jednostki: r = 1, dt = 1."""
import numpy as np
from numba import njit


@njit(cache=True)
def srednie_kierunki(x, th, L, r):
    """<theta>_r: kierunek sumy wektorów sąsiadów (z cząstką i), periodyczne brzegi."""
    N = x.shape[0]
    M = max(1, int(L / r))                     # siatka komórek o boku >= r
    head = np.full((M, M), -1)
    nxt = np.empty(N, np.int64)
    cx, cy = np.empty(N, np.int64), np.empty(N, np.int64)
    for i in range(N):
        cx[i] = int(x[i, 0] / L * M) % M
        cy[i] = int(x[i, 1] / L * M) % M
        nxt[i] = head[cx[i], cy[i]]
        head[cx[i], cy[i]] = i
    c, s, wynik = np.cos(th), np.sin(th), np.empty(N)
    k = min(3, M)                              # bez podwójnego liczenia dla M < 3
    for i in range(N):
        sc = ss = 0.0
        for a in range(k):
            for b in range(k):
                j = head[(cx[i] + a - 1) % M, (cy[i] + b - 1) % M]
                while j >= 0:
                    dx = x[i, 0] - x[j, 0]
                    dy = x[i, 1] - x[j, 1]
                    dx -= L * np.round(dx / L)
                    dy -= L * np.round(dy / L)
                    if dx * dx + dy * dy <= r * r:
                        sc += c[j]
                        ss += s[j]
                    j = nxt[j]
        wynik[i] = np.arctan2(ss, sc)
    return wynik


class Vicsek:
    def __init__(self, N=300, L=7.0, eta=2.0, v=0.03, r=1.0, seed=None):
        self.N, self.L, self.eta, self.v, self.r = int(N), float(L), eta, v, r
        self.rng = np.random.default_rng(seed)
        self.x = self.rng.random((self.N, 2)) * self.L
        self.th = self.rng.uniform(-np.pi, np.pi, self.N)

    def predkosci(self):
        return self.v * np.column_stack((np.cos(self.th), np.sin(self.th)))

    def krok(self):
        nowe = srednie_kierunki(self.x, self.th, self.L, self.r)       # Eq. (2)
        nowe += self.rng.uniform(-self.eta / 2, self.eta / 2, self.N)
        self.x = (self.x + self.predkosci()) % self.L                  # Eq. (1)
        self.th = nowe

    def va(self):
        """Parametr porządku, Eq. (3)."""
        return np.hypot(np.cos(self.th).sum(), np.sin(self.th).sum()) / self.N