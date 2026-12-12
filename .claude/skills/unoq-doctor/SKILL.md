---
name: unoq-doctor
description: Diagnose the Mac to Arduino UNO Q connection (USB, adb, board Linux, claude-bridge app, port forward, MCP) and read board logs. Use when the board is not found, unoq MCP tools fail or are missing, the user asks to check the connection, or to see what the board is doing.
---

# UNO Qの接続診断とログ

上から順に確認し、最初に失敗した段階で対処する。結果は「段階・結果・対処」の表でユーザーに見せる。

## 1. USB
```bash
ioreg -p IOUSB -l -w 0 | grep '"USB Product Name"' | grep -i 'uno q'
```
- 出ない: データ通信できるUSB-Cケーブルか、別のポートを試すよう伝える。ボードの起動直後は20〜30秒かかる。

## 2. adb
```bash
ADB="$(scripts/find-adb.sh)" && "$ADB" devices -l
```
- adbが見つからない: Arduino App Labを一度起動すると`~/Library/Arduino15`にadbが入る。
- 一覧が空: 少し待つ。続くなら`"$ADB" kill-server; "$ADB" start-server`。

## 3. ボードのLinux
```bash
scripts/board.sh 'uptime; arduino-app-cli version'
```
- `up 0 min`なら直前に再起動している。

## 4. アプリ
```bash
scripts/board.sh 'arduino-app-cli app ps'
```
- `claude-bridge`が`running`でない: 電源の入れ直しやApp Labでの別アプリ起動で止まる。ビルド済みなら`scripts/board.sh 'arduino-app-cli app start user:claude-bridge' && scripts/connect.sh`で起動でき、だめなら`/unoq-deploy`する。

## 5. ポート転送とMCP
```bash
scripts/connect.sh
curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:7100/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"doctor","version":"0"}}}'
```
- `200`: MCPサーバーは正常。Claude Codeで`/mcp`から`unoq`を再接続するよう伝える。
- `000`: 転送先で何も動いていない。4に戻る。
- `421`や`403`: Hostヘッダが許可されていない。`localhost`で接続しているか確認する（Wi-Fi接続時は`main.py`の`allowed_hosts`を参照）。

## ログ
- Python（MCPツールの例外、`print`）:
  ```bash
  scripts/board.sh 'arduino-app-cli app logs user:claude-bridge --tail 50'
  ```
- スケッチの`Monitor.println`の出力（終わらないので必ず`timeout`で区切る）:
  ```bash
  timeout 10 scripts/board.sh 'timeout 8 arduino-app-cli monitor' || true
  ```
- `Bridge.call`がタイムアウトしているなら、スケッチ側で関数が`provide`されていないか、ハンドラが止まっている。
- ユーザーにはログを全部貼らず、原因の数行と解釈を伝える。
