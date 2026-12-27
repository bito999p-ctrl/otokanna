# 音カンナ (otokanna)

**Sunoの曲の、キンキン気になる音だけを狙って消します。音色には、なるべく影響を与えません。**

## 使い方: エージェントに読ませる

Claude Code や Codex のような、パソコンの中でプログラムを動かせるAIエージェントに、これを貼るだけです。

```
https://github.com/bito999p-ctrl/otokanna
これを読んで、この曲に音カンナをかけて：（曲のファイルの場所）
```

準備も、かけるのも、エージェントがやってくれます。終わったら元の音と聴きくらべて、
「まだシャリシャリする」「ちょっとこもった」と、そのまま伝えてください。効き具合を変えてかけ直してくれます。

元のファイルはそのまま残ります。チャットだけのAIだと、動かせないことがあります。

> **エージェントへ**: 手順は [AGENTS.md](AGENTS.md) にあります。先にそれを読んでください。
> 直接読むなら https://raw.githubusercontent.com/bito999p-ctrl/otokanna/main/AGENTS.md

## どんな道具？

Sunoで作った曲の高いところには、「キンキン」「シャリシャリ」と鳴りっぱなしの細い音が混ざることがあります。
音カンナは、その音だけを狙って下げる道具です。
**v6.1 の曲でもキンキンは残ることがあるので、かけるのをおすすめします。**

曲ごとに 8〜16 kHz へ滑らかな線を引き、線より上に出たところだけを線まで下げます。
鉋（かんな）が木の出っぱりだけを薄く削るのと同じです。
高域全体を下げるEQではないので、音色が変わりにくく、こもりにくいのが特徴です。
元の音が静かなところでは引かないので、打つ音の前後に「シャー」がにじみにくくしてあります。

## 自分の手で使うなら

1. [Python 3](https://www.python.org/downloads/) を入れる（Windowsは「Add python.exe to PATH」にチェック）
2. **[Zipをダウンロード](https://github.com/bito999p-ctrl/otokanna/archive/refs/heads/main.zip)** して解凍し、そのフォルダで `python -m pip install -r requirements.txt`（最初の1回だけ）
3. Windows は、曲のファイルを `drop_wav_here.bat` に重ねて落とす（まとめて複数でもOK。名前に `&` が入った曲は、先に名前を変えてください）。
   コマンドなら `python otokanna.py 曲.wav`

WAV / FLAC / MP3 を読めます。同じ場所に「曲_clean.wav」（32bit float）ができます。もう一度かけると上書きされます。
4分の曲で2分くらいかかります（パソコンによります）。

Macは `python` を `python3` に読みかえてください。確認したのは Windows 11 だけで、Mac と Linux ではまだ試していません。

### 効き具合

| こんなとき | コマンド |
|---|---|
| まだシャリシャリする | `python otokanna.py 曲.wav --line-db -2` |
| こもった、取りすぎた | `python otokanna.py 曲.wav --line-db 2` |
| 効果を60%にする | `python otokanna.py 曲.wav --amount 0.6` |

「飛び出し 41 本 → 0 本」のような表示は測った数で、音の良し悪しの点数ではありません。最後は元の音と聴きくらべて決めてください。

## かける場所

マスタリングのいちばん最初、2ミックスにかけます。ステム分けをするなら、その前です。

## 効かないもの

- シンバルや「サ行」のような、一瞬だけ刺さる音（ディエッサーなどの出番です）
- 8 kHz より下、16.4 kHz より上の音
- 生演奏や自分で打ち込んだ曲には、基本的に不要です

## 決まり

[MIT License](LICENSE.txt)。無料で、売る曲にも、依頼されたマスタリングにも、改造や配り直しにも使えます。
配り直すときは `LICENSE.txt` を一緒に入れてください。無保証です。処理した曲にクレジットは要りません。

---

**English**: Give your coding agent this URL and say "read this and run it on my song"; the steps are in [AGENTS.md](AGENTS.md). *Otokanna* ("sound plane", after the Japanese wood plane that shaves off only what sticks out) is a small Python tool for songs made with Suno. It removes the ringing, shrill tones and leaves the timbre as untouched as possible. It draws a smooth line over the 8–16 kHz spectrum of each song and pulls down only the narrow, constantly ringing tones that stick out above it. It subtracts only where the source has energy, so the linear-phase filter does not smear hiss into quiet gaps.
`pip install -r requirements.txt`, then `python otokanna.py song.wav` writes `song_clean.wav`. Tested on Windows 11 only.
