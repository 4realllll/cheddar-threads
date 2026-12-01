"""Синтез звуков Чеддера и сведение со сценой. Все звуки — синус/шум, без чужих сэмплов.
Правило: звук привязан к действию Чеддера или телефона; карточки без звука; без храпа."""
import numpy as np, wave, subprocess
SR = 44100
_rng = np.random.default_rng(7)

def env(n, a=0.005, r=0.05):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def glide(f0, f1, dur, vol, r=None, vib=0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.linspace(f0, f1, n) * (1 + vib * np.sin(2 * np.pi * 28 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, r=r or dur / 2.5) * vol
def squeak(f0=2200, f1=3200, dur=0.08, vol=0.33): return glide(f0, f1, dur, vol, vib=0.03)

# --- голос Чеддера ---
def hi():      return np.concatenate([squeak(2000, 2900), np.zeros(int(0.05 * SR)), squeak(2300, 3400, 0.11)])  # «пи-пи!» приветствие
def oy():      return squeak(3600, 2400, 0.2, 0.32)                                                          # «ой!» шок
def giggle():
    out = []
    for k in range(5): out += [squeak(3000 - k * 150, 2500 - k * 150, 0.07, 0.26), np.zeros(int(0.05 * SR))]
    return np.concatenate(out)                                                                                # хихиканье
def hmm():     return glide(420, 300, 0.35, 0.2, r=0.15)                                                     # «хм» раздумье
def aha():     return np.concatenate([glide(500, 1300, 0.1, 0.25, r=0.06), squeak(2600, 3600, 0.1, 0.3)])    # «ага!» указывает
def sleepy():  return glide(950, 720, 0.6, 0.04, r=0.3)                                                      # тихий сонный свист
def chatter(dur=0.45):                                                                                        # дрожь (макс. 2 раза за ролик)
    n = int(dur * SR); out = np.zeros(n); step = int(SR / 16)
    for i in range(0, n - 400, step): out[i:i + 300] += _rng.standard_normal(300) * np.exp(-np.arange(300) / 50) * 0.04
    return out * np.sin(np.pi * np.arange(n) / n)

# --- предметы и события ---
def phone_buzz(dur=0.28):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 150 * t)) * 0.12 * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * t))
    return s * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.03)
def msg_tone(): return glide(1480, 1480, 0.18, 0.12, r=0.06)
def tick():     return glide(2400, 2400, 0.03, 0.12, r=0.01)
def whoosh(dur=0.22):
    n = int(dur * SR); x = _rng.standard_normal(n)
    return np.convolve(x, np.ones(12) / 12, "same") * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.35
def ding():     return glide(1568, 1568, 0.6, 0.28, r=0.18) + glide(2093, 2093, 0.6, 0.18, r=0.14)
def chime():
    out = np.zeros(int(0.9 * SR))
    for k, f in enumerate([784, 988, 1175, 1568]):
        s = glide(f, f, 0.45, 0.22, r=0.15); i = int(k * 0.08 * SR); out[i:i + len(s)] += s
    return out
def dun():      return np.concatenate([glide(196, 190, 0.25, 0.35, r=0.12), glide(147, 140, 0.5, 0.4, r=0.25)])

def mix(events, dur, out_wav, peak=0.7):
    """events: [(time_s, np.array), ...]"""
    buf = np.zeros(int((dur + 2) * SR))
    for t0, s in events:
        i = int(t0 * SR); buf[i:i + len(s)] += s
    buf = buf[:int(dur * SR)]
    buf = buf / max(1e-9, np.max(np.abs(buf))) * peak
    st = (np.repeat(buf[:, None], 2, 1) * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

def mux(video, wav, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
