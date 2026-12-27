"""Som sintetizado da cena 1. python odin_cena1_som.py saida.wav"""
import sys, wave, numpy as np
sr, D, E = 44100, 10., 5.; t = np.arange(int(sr * D)) / sr; r = np.random.default_rng(7); out = np.zeros_like(t)
def filtra(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(F * np.clip((f - lo * .7) / (lo * .3 + 1), 0, 1) * np.clip((hi * 1.3 - f) / (hi * .3), 0, 1), len(x))
def n(lo, hi): x = filtra(r.normal(size=len(t)), lo, hi); return x / np.abs(x).max()
env = lambda a, at, cai: np.where(t < a, 0, np.clip((t - a) / at, 0, 1) * np.exp(-np.maximum(0, t - a - at) / cai)); antes = np.clip((E + .15 - t) / .2, 0, 1)
out += antes * (.16 * n(1500, 9000) + .30 * n(40, 260) * (1 + .5 * np.sin(t * 1.7)))                        # chuva e mar bravo
for a, g in ((.40, .8), (2.2, .6), (3.65, .75)): out += antes * g * n(30, 160) * env(a, .02, .7) + antes * .25 * g * n(300, 3000) * env(a, .005, .08)  # trovão
f = 62 + 26 * np.sin(np.clip(t - 3.2, 0, 1.8) * 1.7); rug = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * (.6 + .4 * n(20, 60)); out += .34 * filtra(rug, 50, 900) * np.clip((t - 3.2) / .5, 0, 1) * np.clip((4.72 - t) / .12, 0, 1)  # rugido
out *= np.where((t > 4.72) & (t < E), .06, 1)                                                                 # meio segundo de vazio antes do espirro
out += .95 * n(35, 220) * env(E, .004, .45) + .60 * n(700, 6000) * env(E, .003, .10) + .30 * n(250, 1800) * env(E, .02, .9)  # espirro
q = np.clip(t - E - .1, 0, 9); out += .22 * np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-q * .55) + 160) / sr) * env(E + .1, .05, .75)   # assobio da serpente sumindo
for h, g in ((1568, .20), (2349, .14), (3136, .10)): out += g * np.sin(2 * np.pi * h * t) * env(7.08, .004, .45)                    # plim
out += .10 * n(80, 500) * np.clip((t - 6.6) / 1.2, 0, 1) * (.55 + .45 * np.sin(t * 1.9))                    # água calma
out = np.tanh(out * 1.15); out *= .84 / np.abs(out).max(); w = wave.open(sys.argv[1], "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()
