# 音カンナ: AIエージェント向けの手順

Sunoの曲の、キンキン・シャリシャリと鳴りっぱなしの細い音だけを下げる道具です。音色にはなるべく影響を与えません。
持ち主に「この曲に音カンナをかけて」と頼まれたら、この順に進めてください。
*(English version: [AGENTS.en.md](AGENTS.en.md). Reply to the user in their language.)*

## 1. 用意（最初の1回だけ）

1. このフォルダが手元になければ取ってくる。
   `git clone https://github.com/bito999p-ctrl/otokanna.git`
   git がなければ https://github.com/bito999p-ctrl/otokanna/archive/refs/heads/main.zip を解凍する。
2. Python 3 があるか確かめる。なければ、入れてよいか持ち主に聞く。
3. このフォルダの中に専用の環境を作る。
   - Windows: `python -m venv .venv` → `.venv\Scripts\python -m pip install -r requirements.txt`
   - Mac / Linux: `python3 -m venv .venv` → `.venv/bin/python -m pip install -r requirements.txt`

以下の `PY` は、いま作った `.venv` の python に読みかえる。

## 2. かける

```
PY otokanna.py "曲.wav" "曲_clean.wav"
```

- 入力は WAV / FLAC / MP3。出力は 32bit float の WAV。元のファイルは変わらない。
- **同じ名前の出力があると上書きする。** 先に確かめて、あれば `曲_clean2.wav` のように別の名前にする。
- 4分の曲で2分くらいかかる。途中で止めない。
- Windowsで日本語の表示が崩れるときは、環境変数 `PYTHONUTF8=1` を付ける。
- 表示の言葉は `--lang ja` / `--lang en` で選べる。省くとパソコンの設定に合わせる。
- 曲が決まっていなければ、どの曲か聞く。対象は Suno で作った曲の 2ミックス（v6.1 の曲にもすすめてよい）。ステム分けやマスタリングをするなら、その前にかける。

## 3. 伝える

- できたファイルの場所と、表示された「飛び出し ○ 本 → ○ 本」を短く伝える。
- 本数は測った数で、音の良し悪しの点数ではない。音を聴いていないのに「良くなった」と書かない。
- 元の音と聴きくらべてもらい、感想を聞く。

## 4. 感想に合わせてかけ直す

かけ直すときは、いつも**元のファイル**から。`_clean.wav` に重ねがけしない。

| 持ち主の言葉 | 足すもの |
|---|---|
| まだキンキン、シャリシャリする | `--line-db -2` |
| こもった、取りすぎた | `--line-db 2` |
| もう少し弱く、自然に | `--amount 0.6` |

`--line-db 2` では「飛び出し」の本数がほとんど減らないことがある。数える基準が同じ +2 dB だからで、失敗ではない。「8-16 kHz 全体の変化」と耳で判断してもらう。

シンバルや「サ行」が一瞬だけ刺さる、8 kHz より下や 16.4 kHz より上が気になる、という場合は、この道具では直らない。
そう伝えて、強くかけ直してごまかさない。生演奏や打ち込みの曲には、基本的に不要。

確認済みなのは Windows 11 だけ。Mac / Linux でうまく動かなければ、そのまま伝える。
