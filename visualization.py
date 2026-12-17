"""Interaktywna wizualizacja. Spacja: pauza, R: restart, F: pełny ekran."""
from collections import deque
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection
from matplotlib.widgets import Slider, Button
from vicsek import Vicsek

PRESETY = {  # Fig. 1 z artykułu: N, L, eta
    "(a) start": (300, 7, 2.0), "(b) grupy": (300, 25, 0.1),
    "(c) szum": (300, 7, 2.0), "(d) porządek": (300, 5, 0.1)}

plt.style.use("dark_background")
fig = plt.figure(figsize=(13, 7.5), facecolor="#0b0f1a")
ax = fig.add_axes([0.02, 0.05, 0.55, 0.88], aspect="equal")
axv = fig.add_axes([0.64, 0.70, 0.33, 0.22])

def suwak(y, nazwa, lo, hi, start, skok):
    return Slider(fig.add_axes([0.68, y, 0.25, 0.03]), nazwa, lo, hi,
                  valinit=start, valstep=skok, color="#4cc9f0")

s_N = suwak(0.55, "N", 10, 3000, 300, 10)
s_L = suwak(0.49, "L", 3, 50, 7, 0.5)
s_eta = suwak(0.43, "szum η", 0, 6.28, 2.0, 0.02)
s_v = suwak(0.37, "v", 0.003, 0.3, 0.03, 0.001)
s_r = suwak(0.31, "r", 0.2, 3, 1.0, 0.1)
s_k = suwak(0.25, "kroki/klatkę", 1, 20, 2, 1)

stan = {"pauza": False}
linia_va, = axv.plot([], [], color="#4cc9f0")
axv.set(ylim=(0, 1.02), xlabel="t", ylabel=r"$v_a$")

def restart(*_):
    m = Vicsek(s_N.val, s_L.val, s_eta.val, s_v.val, s_r.val)
    stan.update(m=m, t=0, hist=deque([m.x.copy()], maxlen=21), va=deque(maxlen=600))
    ax.clear()
    ax.set(xlim=(0, m.L), ylim=(0, m.L), xticks=[], yticks=[], facecolor="#0b0f1a")
    stan["slady"] = LineCollection([], linewidths=0.8, alpha=0.45)
    ax.add_collection(stan["slady"])
    u = np.cos(m.th), np.sin(m.th)
    stan["q"] = ax.quiver(m.x[:, 0], m.x[:, 1], *u, m.th, cmap="hsv", clim=(-np.pi, np.pi),
                          scale=45, width=0.0028, headwidth=4, pivot="mid")

def klatka(_):
    m, q = stan["m"], stan["q"]
    m.eta, m.v, m.r = s_eta.val, s_v.val, s_r.val   # zmiana "w locie"
    if not stan["pauza"]:
        for _ in range(int(s_k.val)):
            m.krok()
            stan["t"] += 1
            stan["hist"].append(m.x.copy())
            stan["va"].append((stan["t"], m.va()))
    q.set_offsets(m.x)
    q.set_UVC(np.cos(m.th), np.sin(m.th), m.th)
    if len(stan["hist"]) > 1:
        h = np.array(stan["hist"]).transpose(1, 0, 2).copy()   # (N, czas, 2)
        skok = (np.abs(np.diff(h, axis=1)) > m.L / 2).any(axis=2)
        h[:, 1:][skok] = np.nan                                # przejście przez brzeg
        stan["slady"].set_segments(h)
        stan["slady"].set_color(plt.cm.hsv((m.th + np.pi) / (2 * np.pi)))
    if stan["va"]:
        t, va = zip(*stan["va"])
        linia_va.set_data(t, va)
        axv.set_xlim(t[0], max(t[-1], t[0] + 100))
    axv.set_title(rf"$v_a$ = {m.va():.3f}    ρ = N/L² = {m.N / m.L**2:.2f}    t = {stan['t']}")

przyciski = []
def przycisk(poz, napis, akcja):
    b = Button(fig.add_axes(poz), napis, color="#1b2440", hovercolor="#33457a")
    b.on_clicked(akcja)
    przyciski.append(b)

def preset(nazwa):
    def akcja(_):
        for s, w in zip((s_N, s_L, s_eta), PRESETY[nazwa]):
            s.set_val(w)
        s_v.set_val(0.03)
        s_r.set_val(1.0)
        restart()
        stan["pauza"] = nazwa.startswith("(a)")
    return akcja

for i, nazwa in enumerate(PRESETY):
    przycisk([0.63 + 0.18 * (i % 2), 0.15 - 0.065 * (i // 2), 0.16, 0.05], nazwa, preset(nazwa))
przycisk([0.63, 0.02, 0.16, 0.05], "Pauza / start", lambda _: stan.update(pauza=not stan["pauza"]))
przycisk([0.81, 0.02, 0.16, 0.05], "Restart", restart)

def klawisz(e):
    if e.key == " ":
        stan["pauza"] = not stan["pauza"]
    elif e.key == "r":
        restart()

fig.canvas.mpl_disconnect(fig.canvas.manager.key_press_handler_id)
fig.canvas.mpl_connect("key_press_event", lambda e: plt.get_current_fig_manager().full_screen_toggle()
                       if e.key == "f" else klawisz(e))
s_N.on_changed(restart)
s_L.on_changed(restart)
fig.suptitle("Model Vicseka (kolor = kierunek ruchu)", x=0.3)
restart()
anim = FuncAnimation(fig, klatka, interval=30, cache_frame_data=False)
plt.show()