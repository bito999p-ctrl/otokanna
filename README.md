# 音カンナ (otokanna)

**AI生成曲のシャリシャリを、ひとけずり。**

AI生成曲（Sunoなど）の高い音に出る、細く飛び出した「鳴りっぱなしの音」だけを下げる道具です。

曲ごとに 8〜16 kHz へ滑らかな線を引き、線より上に出たところだけを線まで下げます。
鉋（かんな）が木の出っぱりだけを薄く削るように、残りの音には手をつけません。
高域全体を下げるEQではないので、こもりにくいのが特徴です。
元の音が静かなところでは引かないので、打つ音の前後に「シャー」がにじみにくくしてあります。

**[Zipをダウンロード](https://github.com/bito999p-ctrl/otokanna/archive/refs/heads/main.zip)**

## 準備（最初の1回だけ）

1. [Python 3](https://www.python.org/downloads/) を入れる（Windowsは「Add python.exe to PATH」にチェック）
2. ダウンロードしたフォルダで次を実行

```
python -m pip install -r requirements.txt
```

Macは `python` を `python3` に読みかえてください。確認したのは Windows 11 だけで、Mac と Linux ではまだ試していません。

## 使い方

- **Windows**: 曲のファイルを `drop_wav_here.bat` に重ねて落とす（まとめて複数でもOK。名前に `&` が入った曲は、先に名前を変えてください）
- **コマンド**: `python otokanna.py 曲.wav`
- **AIエージェントに頼む**（Claude Code、Codex など、パソコンでプログラムを動かせるもの）: このフォルダを渡して「READMEを読んで、この曲にかけて」

WAV / FLAC / MP3 を読めます。同じ場所に「曲_clean.wav」（32bit float）ができて、元のファイルはそのまま残ります。
もう一度かけると、前の「曲_clean.wav」は上書きされます。4分の曲で2分くらいかかります（パソコンによります）。

## 効き具合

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

**English**: *Otokanna* ("sound plane", after the Japanese wood plane that shaves off only what sticks out) is a small Python tool for AI-generated music (Suno etc.). It draws a smooth line over the 8–16 kHz spectrum of each song and pulls down only the narrow, constantly ringing tones that stick out above it. It subtracts only where the source has energy, so the linear-phase filter does not smear hiss into quiet gaps.
`pip install -r requirements.txt`, then `python otokanna.py song.wav` writes `song_clean.wav`. Tested on Windows 11 only.
