#  Model Vicseka: od chaosu do porządku

Implementacja w Pythonie modelu cząstek samonapędzających się z artykułu:

> T. Vicsek, A. Czirók, E. Ben-Jacob, I. Cohen, O. Shochet,
> *Novel Type of Phase Transition in a System of Self-Driven Particles*,
> Phys. Rev. Lett. **75**, 1226 (1995).

## Jak działa model

Cząstki poruszają się ze stałą prędkością `v` po kwadracie o boku `L` z periodycznymi brzegami. W każdym kroku cząstka przyjmuje średni kierunek sąsiadów w promieniu `r` (razem z własnym), z dodanym losowym zaburzeniem:

$$\mathbf{x}_i(t+1) = \mathbf{x}_i(t) + \mathbf{v}_i(t)\,\Delta t$$

$$\theta_i(t+1) = \langle\theta(t)\rangle_r + \Delta\theta, \qquad \Delta\theta \in [-\eta/2,\ \eta/2]$$

Uporządkowanie mierzy parametr porządku:

$$v_a = \frac{1}{Nv}\left|\sum_{i=1}^{N}\mathbf{v}_i\right|$$

`v_a ≈ 0` oznacza chaos, a `v_a ≈ 1` ruch w jednym kierunku.

## Pliki

| Plik | Opis |
|---|---|
| `vicsek.py` | model |
| `wizualizacja.py` | interaktywna animacja |
| `eksperymenty.py` | symulacje i odpowiedniki Fig. 1–3 |
| `wykresy_porzadek.py` | dodatkowe wykresy z zapisanych wyników |
| `dane_sredni.json` | częściowe wyniki symulacji |
| `requirements.txt` | wymagane biblioteki |

## Instalacja

```bash
pip install -r requirements.txt
```

## Uruchamianie

### Wizualizacja

```bash
python wizualizacja.py
```

| Sterowanie | Działanie |
|---|---|
| suwaki `N`, `L` | liczba cząstek i rozmiar pola (restartują układ) |
| suwaki `η`, `v`, `r` | szum, prędkość, promień oddziaływania (działają w locie) |
| suwak `kroki/klatkę` | tempo animacji |
| przyciski (a)–(d) | układy z Fig. 1 |
| `Spacja`, `R`, `F` | pauza, restart, pełny ekran |

### Eksperymenty

```bash
python eksperymenty.py szybki    # także: sredni, pelny
```

Wyniki trafiają do `dane_<tryb>.json`, więc przerwane obliczenia można wznowić. Po zakończeniu powstają pliki `fig1.png`, `fig2a.png`, `fig2b.png`, `fig3a.png` i `fig3b.png`.

### Wykresy o przejściu chaos → porządek

```bash
python wykresy_porzadek.py                    # domyślny plik z danymi
python wykresy_porzadek.py dane_sredni.json   # wybrany plik
```

## Scenariusz pokazu (propozycja)

1. Przycisk **(b)**: mała gęstość i mały szum, powstają grupy.
2. Przycisk **(d)**: duża gęstość i mały szum, wszyscy lecą razem.
3. Powolne zwiększanie `η`: porządek zanika.

## Uwagi do porównania z artykułem

- Artykuł nie podaje liczby kroków symulacji, więc dokładna zgodność punktów nie jest gwarantowana.
- Wykładniki (w artykule β = 0,45 ± 0,07 i δ = 0,35 ± 0,06) silnie zależą od wyboru punktu krytycznego.
- Fig. 3(a) w artykule ma w podpisie ρ = 0,4, ale parametry z Fig. 2(a) dają ρ ≈ 4. Prawdopodobnie to literówka.

## Stan projektu

- Dane w `dane_sredni.json` są niepełne i liczone z różną długością uśredniania. Do prezentacji warto przeliczyć wszystko jednym trybem.
- Rysowanie wykresów w `eksperymenty.py` i `wykresy_porzadek.py` nie zostało jeszcze przetestowane.
- Animacja wymaga sprawdzenia na komputerze z ekranem.