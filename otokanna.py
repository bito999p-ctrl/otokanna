"""音カンナ (otokanna)  Copyright (c) 2026 Sonografica  MIT License (LICENSE.txt)

Sunoの曲の高域 8-16 kHz に出る、細く飛び出した「鳴りっぱなしの音」だけを下げます。
曲ごとの周波数の山に滑らかな線を引き、線より上に出た分だけを線まで下げます（線より下は触りません）。

  ふつう = Sunoの曲に特有の、50 Hz の倍数（+-1 Hz）に並ぶ音だけ。左右の広がり（L と R の差）には触らない
  --more = 線より上に出た細い音を全部。まだ痛いとき用

  線     = 約1.3 Hz 刻みのスペクトルの、周囲 +-300 Hz の85パーセンタイル → 平滑化（sigma 250 Hz）
  1回目  = 曲全体（音の大きい30 %のフレーム、線 +0.3 dB）
  2回目  = 20秒ごと（一部だけで鳴る音用、線 +2 dB）
  カット = 直線位相FIR（前後の時間ずれなし）
  仕上げ = 元の音が静かな所では引かない（打つ音の前後に「シャー」がにじまないように）

使い方:  python otokanna.py 入力.wav [出力.wav] [--more] [--line-db 0] [--amount 1]
  出力を省くと「入力_clean.wav」（--more は「入力_clean_more.wav」）。元のファイルは変更しません。
  --line-db  線の高さ。-2 でもっと取る、+2 で控えめ
  --amount   効き具合 0-1。0.6 なら 60 %
  --lang     表示の言葉 ja / en。省くとパソコンの設定に合わせる

English: lowers only the narrow, constantly ringing tones that stick out of a smooth line at 8-16 kHz in Suno songs.
  python otokanna.py input.wav [output.wav] [--more] [--line-db 0] [--amount 1] [--lang en]
  By default only the tones on multiples of 50 Hz, typical of Suno, and the stereo sides (L minus R) stay untouched;
  --more takes every narrow tone above the line, on both channels.
  Writes input_clean.wav (input_clean_more.wav with --more) and never changes the input. --line-db -2 takes more, +2 takes less. See README.en.md.
"""
import argparse, os, sys
import numpy as np
import soundfile as sf
from scipy import fft as sfft
from scipy.ndimage import gaussian_filter1d, rank_filter
from scipy.signal import convolve2d, istft, oaconvolve, stft

N, TAPS, M = 32768, 65537, 131072
LINE_LO, LINE_HI, WHOLE_MARGIN, SEC_MARGIN, MAX_CUT = 7800, 16400, 0.3, 2.0, 24.0
WIN = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / N)
HT = (TAPS - 1) // 2
FIRWIN = 0.5 + 0.5 * np.cos(np.pi * np.arange(-HT, HT + 1) / HT)


def spectrum(x, k0, k1, loud):
    nf = (len(x) - N) // (N // 2) + 1
    P = np.empty((nf, k1 - k0)); tot = np.empty(nf)
    for i in range(nf):
        X = sfft.rfft(x[i * N // 2:i * N // 2 + N] * WIN)
        p = X.real ** 2 + X.imag ** 2
        P[i] = p[k0:k1]; tot[i] = p[1:N // 2].sum()
    if loud:
        P = P[tot >= np.sort(tot)[int(0.7 * nf)]]
    return P.mean(axis=0)


def draw_line(d, df, margin):
    size = 2 * int(300 / df) + 1
    p = rank_filter(d, int(size * 0.85), size=size, mode="reflect")
    return gaussian_filter1d(p, 250 / df, mode="reflect", truncate=4) + margin


def fir(g, k0):
    lin = np.ones(N // 2 + 1)
    lin[k0:k0 + len(g)] = 10 ** (g / 20)
    H = np.interp(np.arange(M // 2 + 1) * (N / M), np.arange(N // 2 + 1), lin)
    h = sfft.irfft(H, M)
    return np.roll(h, HT)[:TAPS] * FIRWIN


def cut(x, g, k0):
    h = fir(g, k0)
    return np.stack([oaconvolve(c, h, mode="same") for c in x.T], axis=1) if x.ndim > 1 else oaconvolve(x, h, mode="same")


def tones(d, c, f, df, over):
    """線 c より over dB を超えて出た山: [(位置, 50 Hz の倍数 +-1 Hz に立っているか)]"""
    r = []
    for i in range(3, len(d) - 3):
        if d[i] - c[i] > over and d[i] >= d[i - 1] and d[i] > d[i + 1]:
            a, b, e = d[i - 1:i + 2]
            hz = f[i] + df * 0.5 * (a - e) / (a - 2 * b + e)
            r.append((i, abs(hz - 50 * round(hz / 50)) <= 1))
    return r


def solve_gain(m, fs, margin, loud, its, more=False):
    df = fs / N
    k0, k1 = int(6000 / df), min(N // 2, int(np.ceil(18200 / df)))
    db = lambda p: 10 * np.log10(p + 1e-20)
    d0 = d = db(spectrum(m, k0, k1, loud))
    c = draw_line(d0, df, margin)
    f = (np.arange(k0, k1)) * df
    w = np.clip(np.minimum((f - LINE_LO) / 300, (LINE_HI - f) / 300), 0, 1)
    sel = (d0 > c) & (w > 0)
    if not more:
        on = np.zeros(len(d0), bool)
        for i, grid in tones(d0, c, f, df, 0):
            if grid:
                on[i - 3:i + 4] = True
        sel &= on
    if not sel.any():
        return None
    g = np.zeros(k1 - k0)
    for it in range(its):
        if it:
            d = db(spectrum(cut(m, g, k0), k0, k1, loud))
        g[sel] = np.clip(g[sel] - (d - c)[sel] * w[sel], -MAX_CUT, 0)
    return g, k0


def line_ceiling(x, fs, line_db=0.0, amount=1.0, more=False):
    """x: (n, 2) float -> (y, log)。more=False は 50 Hz の倍数に並ぶ音だけを左右の真ん中から（L と R の差は元のまま）、True は線より上を全部"""
    n = len(x)
    if amount <= 0 or n < 4 * N or fs / 2 < LINE_HI:
        return x, {"applied": False}
    log = {"applied": True}
    y = x
    s = solve_gain(x.mean(axis=1), fs, WHOLE_MARGIN + line_db, True, 4, more)
    if s:
        g = s[0] * amount
        y = cut(x, g, s[1])
        log["deepest_whole"] = [{"hz": int(round((k + s[1]) * fs / N)), "db": round(float(g[k]), 1)}
                                for k in _peaks(-g, int(60 / (fs / N)))[:10]]
    W, pad = 20 * fs, 2 * fs
    out = np.zeros_like(x); ww = np.zeros(n)
    for a in range(-W // 2, n, W // 2):
        i0, i1 = max(a, 0), min(a + W, n)
        if i1 - i0 < fs:
            continue
        z = y[i0:i1]
        if i1 - i0 > 8 * fs and np.abs(z).max() > 0.01:
            p0, p1 = max(i0 - pad, 0), min(i1 + pad, n)
            s = solve_gain(y[p0:p1].mean(axis=1), fs, SEC_MARGIN + line_db, False, 2, more)
            if s:
                e0, e1 = max(p0, i0 - TAPS), min(p1, i1 + TAPS)
                z = cut(y[e0:e1], s[0] * amount, s[1])[i0 - e0:i1 - e0]
        w = 0.5 - 0.5 * np.cos(2 * np.pi * (np.arange(i0, i1) - a) / W)
        out[i0:i1] += z * w[:, None]; ww[i0:i1] += w
    ok = ww > 1e-6
    out[ok] /= ww[ok, None]; out[~ok] = y[~ok]
    out = keep_quiet(x, out, fs)
    if not more:
        out = x + (out - x).mean(axis=1, keepdims=True)     # 左右に同じ分だけ引く = 差（広がり）は元のまま
    return out, log


def keep_quiet(x, y, fs):
    """引いた分 (x - y) を、その瞬間に元の音がある所だけに使う。元が静かな所は元のまま残す"""
    w = 512 * max(1, round(fs / 48000)); hop = w // 4
    pad, step = 32 * w, 1024 * w
    out = np.empty_like(x); tiny = 1e-20
    kern = np.ones((5, 1)) / 5
    for a in range(0, len(x), step):
        p0, p1 = max(a - pad, 0), min(a + step + pad, len(x))
        for c in range(x.shape[1]):
            s = x[p0:p1, c]; d = s - y[p0:p1, c]
            S = stft(s, fs, nperseg=w, noverlap=w - hop)[2]
            D = stft(d, fs, nperseg=w, noverlap=w - hop)[2]
            ps = convolve2d(np.abs(S) ** 2, kern, "same"); pd = convolve2d(np.abs(D) ** 2, kern, "same")
            g = np.clip((ps / (pd + tiny) - 1) / 3, 0, 1)      # 元 <= 引く分 -> 0、元が 6 dB 以上大きい -> 1
            e = istft(D * g, fs, nperseg=w, noverlap=w - hop)[1][:p1 - p0]
            q = min(step, len(x) - a)
            out[a:a + q, c] = (s - e)[a - p0:a - p0 + q]
    return out


def _peaks(v, gap):
    v = v.copy(); r = []
    while v.max() > 1 and len(r) < 10:
        k = int(v.argmax()); r.append(k); v[max(0, k - gap):k + gap + 1] = 0
    return r


def spikes(x, fs):
    """(8-16 kHz で線 +2 dB より上の音の数: 50 Hz の倍数, そのほか; 8-16 kHz 全体 dB)。音の大きい30 %で測る"""
    df = fs / N
    k0, k1 = int(6000 / df), min(N // 2, int(np.ceil(18200 / df)))
    d = 10 * np.log10(spectrum(x.mean(axis=1), k0, k1, True) + 1e-20)
    f = np.arange(k0, k1) * df
    b = (f >= 8000) & (f < 16000)
    t = [grid for i, grid in tones(d, draw_line(d, df, 0), f, df, 2) if b[i]]
    return sum(t), len(t) - sum(t), 10 * np.log10((10 ** (d[b] / 10)).sum())


TEXT = {
    "ja": {
        "desc": "音カンナ: 8-16 kHz の細い飛び出しだけを下げる",
        "inp": "入力 (WAV / FLAC / MP3)", "out": "出力 WAV (省略すると 入力_clean.wav、--more は 入力_clean_more.wav)",
        "more": "線より上に出た細い音を全部下げる (まだ痛いとき用。省くとSuno特有の音だけ)",
        "line": "線の高さ dB (-2 = もっと取る, +2 = 控えめ)", "amount": "効き具合 0-1", "lang": "表示の言葉",
        "bad_amount": "--amount は 0 から 1 の間にしてください", "bad_out": "出力の名前は .wav にしてください",
        "missing": "入力が見つかりません: {}", "same": "入力と出力が同じファイルです。別の名前にしてください",
        "skipped": "処理しませんでした（3秒以上・32.8 kHz を超えるサンプルレートの音源が必要です）",
        "mode": ("ふつう（Suno特有の音だけ）", "もっと取る（--more）"),
        "count": "[{}] Suno特有の飛び出し {} 本 → {} 本 / そのほか {} 本 → {} 本 / 8-16 kHz 全体の変化 {:+.2f} dB",
        "deepest": "いちばん下げた所: ", "none": "なし", "wrote": "書き出し: {}"},
    "en": {
        "desc": "otokanna: lowers only the narrow tones that stick out at 8-16 kHz",
        "inp": "input (WAV / FLAC / MP3)", "out": "output WAV (default: input_clean.wav, or input_clean_more.wav with --more)",
        "more": "lower every narrow tone above the line (if it still hurts; default: only the tones typical of Suno)",
        "line": "height of the line in dB (-2 = take more, +2 = take less)", "amount": "strength 0-1", "lang": "display language",
        "bad_amount": "--amount must be between 0 and 1", "bad_out": "the output name must end in .wav",
        "missing": "input not found: {}", "same": "input and output are the same file; choose another name",
        "skipped": "Nothing was done (the audio must be at least 3 seconds long, with a sample rate above 32.8 kHz)",
        "mode": ("normal: only tones typical of Suno", "--more: every narrow tone"),
        "count": "[{}] Suno-type tones sticking out: {} -> {} / others: {} -> {} / overall 8-16 kHz change {:+.2f} dB",
        "deepest": "Deepest cuts: ", "none": "none", "wrote": "Wrote: {}"},
}


def pick_lang(argv):
    """--lang があればそれ、なければパソコンの設定（日本語以外は英語）"""
    for i, v in enumerate(argv):
        if v == "--lang" and i + 1 < len(argv):
            return argv[i + 1] if argv[i + 1] in TEXT else "en"
        if v.startswith("--lang="):
            return v[7:] if v[7:] in TEXT else "en"
    if sys.platform == "win32":
        import ctypes
        return "ja" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x11 else "en"
    v = next((os.environ[k] for k in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(k)), "")
    return "ja" if v.lower().startswith("ja") else "en"


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")     # 表示できない文字があっても止まらない
    t = TEXT[pick_lang(sys.argv[1:])]
    ap = argparse.ArgumentParser(description=t["desc"])
    ap.add_argument("inp", help=t["inp"])
    ap.add_argument("out", nargs="?", help=t["out"])
    ap.add_argument("--more", action="store_true", help=t["more"])
    ap.add_argument("--line-db", type=float, default=0.0, help=t["line"])
    ap.add_argument("--amount", type=float, default=1.0, help=t["amount"])
    ap.add_argument("--lang", choices=list(TEXT), help=t["lang"])
    a = ap.parse_args()
    if not 0 <= a.amount <= 1:
        ap.error(t["bad_amount"])
    out = a.out or os.path.splitext(a.inp)[0] + ("_clean_more.wav" if a.more else "_clean.wav")
    if not out.lower().endswith(".wav"):
        ap.error(t["bad_out"])
    if not os.path.isfile(a.inp):
        ap.error(t["missing"].format(a.inp))
    if os.path.realpath(a.inp) == os.path.realpath(out):
        ap.error(t["same"])
    x, fs = sf.read(a.inp, dtype="float64", always_2d=True)
    y, log = line_ceiling(x, fs, a.line_db, a.amount, a.more)
    if not log["applied"]:
        print(t["skipped"])
        return 1
    (g0, o0, l0), (g1, o1, l1) = spikes(x, fs), spikes(y, fs)
    sf.write(out, y.astype(np.float32), fs, subtype="FLOAT")
    print(t["count"].format(t["mode"][a.more], g0, g1, o0, o1, l1 - l0))
    print(t["deepest"] + (", ".join(f"{p['hz']} Hz {p['db']} dB" for p in log.get("deepest_whole", [])[:5]) or t["none"]))
    print(t["wrote"].format(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
