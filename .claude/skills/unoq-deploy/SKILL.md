---
name: unoq-deploy
description: Build, flash and start an Arduino App on the USB-connected Arduino UNO Q and verify it. Use when the user asks to deploy, upload, flash or run on the board, or after editing files under board-app/.
---

# UNO Qへのデプロイ

## 手順
1. 接続を確認する。失敗したら`/unoq-doctor`に切り替える。
   ```bash
   scripts/board.sh 'arduino-app-cli version'
   ```
2. デプロイする。スケッチのビルドに1〜2分かかるので、Bashのtimeoutは600000にする。
   ```bash
   scripts/deploy.sh            # claude-bridge
   scripts/deploy.sh lesson-1   # board-app/lesson-1 など別のアプリ
   ```
3. 出力の最後を確認する。
   - `✓ App "..." started successfully`なら成功。
   - `[ERROR]`や`error:`があれば、直前のコンパイラ出力から原因を特定する（下の表）。
4. claude-bridgeなら、Pythonのログに`Uvicorn running on http://0.0.0.0:7100`が出ているか確認する。
   ```bash
   sleep 5; scripts/board.sh 'arduino-app-cli app logs user:claude-bridge --tail 20'
   ```
5. MCPツールを変更した場合は、Claude Codeの`/mcp`で`unoq`を再接続するようユーザーに伝える。
6. 結果を一言で伝える（成功か、失敗ならその原因と対処）。

## よくあるエラー
| 症状 | 原因と対処 |
|---|---|
| `stat /data/local/tmp: no such file or directory` | `adb shell`を直接使っている。`scripts/board.sh`経由にする |
| `xxx.h: No such file or directory` | `sketch/sketch.yaml`にライブラリがない。依存も`dependency:`で追加する |
| `no matching function for call to ... provide` | Bridgeで扱えない型。`String`/`int`/`float`/`bool`/`std::vector`にする |
| `error: no devices/emulators found`（途中で） | ボードが再起動した。`/unoq-doctor`で復帰を待ってから再実行する |
| Pythonのログに`Traceback` | `main.py`の例外。該当行を直して再デプロイする |
