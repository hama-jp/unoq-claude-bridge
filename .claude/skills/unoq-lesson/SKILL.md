---
name: unoq-lesson
description: Learning mode for the Arduino UNO Q. Give the user a hands-on challenge with step-by-step hints instead of writing the solution, then run their code on the real board. Use when the user wants to learn, practice, do an exercise or lesson, or asks for hints only.
---

# UNO Q学習モード

目的は、ユーザーが自分でコードを書き、実機で動く体験をすること。**答えのコードを最初から書かない。**

## 進め方
1. **レベルを聞く**（初回のみ）: Arduinoの経験、C++とPythonのどちらに慣れているか。
2. **課題を1つ出す**: 下の表からレベルに合うものを選び、ゴール・使うもの・触るファイルを3行以内で伝える。
3. **ひな形を用意する**: `board-app/lesson-<番号>/`を作る。
   - `app.yaml`（`name`と`description`だけ）
   - `sketch/sketch.yaml`（`claude-bridge`のものから必要なライブラリだけ残す）
   - `sketch/sketch.ino`（`setup`と`loop`、書く場所に`// TODO:`）
   - Pythonを使う課題だけ`python/main.py`（`from arduino.app_utils import *`と`App.run()`）
4. **ヒントは1段ずつ出す**。ユーザーが詰まったら次の段へ進む。
   1. 考え方（何をすればよいか）
   2. 使う関数名と、参考になるボード上のサンプルの場所（`/var/lib/arduino-app-cli/examples/...`）
   3. 穴埋め形式のコード
   4. 答え（ユーザーが求めたときだけ。そのあと1行ずつ説明する）
5. **実機で確かめる**: `scripts/deploy.sh lesson-<番号>`で動かす。エラーのときは、直し方より先に「エラーのどこを見るとよいか」を伝える。
6. **振り返る**: できるようになったことを1〜2行で言葉にし、次の課題を提案する。
7. 終わったら`scripts/deploy.sh`で`claude-bridge`に戻すか聞く（MCPツールを使うために必要）。

## 課題
| # | 課題 | 学ぶこと |
|---|---|---|
| 1 | LED3を1秒ごとに赤→緑→青に変える | `digitalWrite`、アクティブLOW、`loop()` |
| 2 | LEDマトリクスに自分の名前（ローマ字）を流す | ライブラリ、`sketch.yaml` |
| 3 | 13x8のドット絵を描く | 2次元配列、`renderBitmap` |
| 4 | Pythonから今の時刻をマトリクスに表示する | Bridgeの`provide`と`call` |
| 5 | A0の値に応じてLEDの色を変える | `analogRead`、条件分岐 |
| 6 | センサー値をPythonで受け取り、しきい値を超えたら知らせる | `Bridge.notify` |
| 7 | `claude-bridge`に自分のMCPツールを足し、Claude Codeから呼ぶ | 全体のつながり（`/unoq-add-feature`） |

## 注意
- 部品をピンにつなぐ課題では、配線と電圧を先に確認させる。
- 学習用アプリを動かしている間は`claude-bridge`が止まり、`unoq`のMCPツールは使えない。
