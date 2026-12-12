# unoq-claude-bridge

USB接続したArduino UNO QをClaude Codeから操作するプロジェクト。ボード上のPythonアプリがMCPサーバーになり、Claude Codeは`http://localhost:7100/mcp`（adb forward経由）に接続する。

## 構成
```
Claude Code ──MCP (HTTP)──> localhost:7100 ──adb forward──> UNO Q
                                                            ├─ python/main.py  MPU (Linux): MCPツール定義
                                                            │      │ Bridge (RPC)
                                                            └─ sketch/sketch.ino  MCU (STM32): LEDマトリクス・ピン
```
- `board-app/claude-bridge/`がボードに転送するArduino App。Mac側で動くのはadbだけ。
- 機能を足すときに触るのは`sketch.ino`と`main.py`の2ファイル。

## UNO Qの基本
- **MPU**（Qualcomm、Debian Linux）とMCU（STM32U585、Zephyr）の2チップ構成。
- 2つは**Bridge**でつながる。スケッチは`Bridge.provide("名前", 関数)`で公開し、Pythonは`Bridge.call("名前", 引数...)`で呼ぶ。MCUからPythonへの通知は`Bridge.notify`。
- ボード上の操作は`arduino-app-cli`。アプリは`/home/arduino/ArduinoApps/<名前>`、IDは`user:<名前>`。
- 公式サンプルはボードの`/var/lib/arduino-app-cli/examples`にある。初めて使うAPIは、ここを`grep`して実例を確認してから書く。
- Pythonはコンテナ（`python-apps-base`）で動き、`mcp`・`fastapi`・`httpx`などが最初から入っている。追加は`python/requirements.txt`。
- ハードウェア
  - LEDマトリクス: 13列×8行、単色。文字描画は`ArduinoGraphics`
  - RGB LED: LED3/LED4。`LED_BUILTIN`〜`LED_BUILTIN+5`がLED3のR,G,B、LED4のR,G,B。**アクティブLOW**
  - Qwiicコネクタ: `Wire1`（Modulinoシリーズ）
  - アナログ入力: A0〜A5（既定10bit）

## コマンド
| 目的 | コマンド |
|---|---|
| デプロイ（転送・ビルド・書き込み・起動・ポート転送） | `scripts/deploy.sh [アプリ名]` |
| ポート転送だけ張り直す（USB抜き差し後） | `scripts/connect.sh` |
| ボードでコマンド実行 | `scripts/board.sh '<command>'` |
| Pythonのログ | `scripts/board.sh 'arduino-app-cli app logs user:claude-bridge --tail 50'` |

スキル: `/unoq-deploy`、`/unoq-doctor`（接続診断とログ）、`/unoq-add-feature`、`/unoq-lesson`（学習モード）

## 守ること
- **Bridgeハンドラで時間のかかる処理をしない。** スクロールなどは要求を変数に積み、`loop()`で処理する。共有変数は`k_mutex`で守る。
- **`adb shell`を直接使わず`scripts/board.sh`を使う。** adbが`TMPDIR=/data/local/tmp`を設定し、ビルドが失敗するため。
- **LEDマトリクスはASCIIのみ。** 日本語はローマ字にしてから`matrix_scroll_text`に渡す。
- スケッチのライブラリは`sketch/sketch.yaml`に書く。依存ライブラリも`dependency:`で並べる。
- `main.py`を変えたら`scripts/deploy.sh`で反映し、Claude Codeで`/mcp`から再接続するとツール一覧が更新される。
- ピンに部品をつなぐ前に、電圧（MCUのI/Oは3.3V系）と配線を公式ドキュメントで確認する。

## 学習モード
ユーザーが「学習モード」「練習したい」「ヒントだけ」と言ったら、答えのコードを全部書かない。`/unoq-lesson`に従う。

## コーディング規約
- docstringとテスト記述は英語。実装の背景を説明するコメントは日本語。絵文字は使わない。
- Pythonは`uvx ruff format --line-length 120`と`uvx ruff check --line-length 120`を通す。
