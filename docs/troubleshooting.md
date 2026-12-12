# 困ったとき

まずはClaude Codeに「UNO Qにつながらない」と伝えてください。`/unoq-doctor`スキルが、USBからMCPまで順に確認して原因を探します。以下は、自分で確かめるときのための一覧です。

## ボードが見つからない

`scripts/board.sh`で`no devices/emulators found`と出る場合です。

- データ通信できるUSB-Cケーブルか確認する（充電専用ケーブルでは見えません）
- 電源を入れた直後やビルドの途中は、ボードが再起動して20〜30秒見えなくなることがあります。少し待ってから再実行してください
- それでも見えない場合は、adbを再起動します
  ```bash
  ADB="$(scripts/find-adb.sh)"; "$ADB" kill-server; "$ADB" start-server; "$ADB" devices
  ```

## `adb not found`と出る

Arduino App Labを一度起動すると、adbが`~/Library/Arduino15`に展開されます。Android SDKのadbを使う場合は、環境変数`ADB`にパスを設定してください。

## デプロイでエラーになる

| 表示 | 原因と対処 |
|---|---|
| `stat /data/local/tmp: no such file or directory` | `adb shell`から直接`arduino-app-cli`を実行している。`scripts/board.sh`経由で実行する（`TMPDIR`を直している） |
| `xxx.h: No such file or directory` | `sketch/sketch.yaml`にライブラリが書かれていない |
| `no matching function for call to ... provide` | Bridgeで扱えない型を使っている。引数と戻り値を単純な型にする |

## Claude Codeに`unoq`のツールが出てこない

1. Claude Codeで`/mcp`を開き、`unoq`の状態を見る
2. `failed`なら、ポート転送を張り直してから再接続する
   ```bash
   scripts/connect.sh
   ```
3. それでもだめなら、アプリが動いているか確認する
   ```bash
   scripts/board.sh 'arduino-app-cli app ps'
   ```
   `claude-bridge`が`running`でなければ`scripts/deploy.sh`を実行します。ボードの電源を入れ直したときや、App Labで別のアプリを起動したときは、`claude-bridge`は止まっています。

## ブラウザで`localhost:7000`を開くと`403`になる

macOSの7000番ポートはAirPlayレシーバーが使っています。このプロジェクトは7100番を使います。

## `421 Misdirected Request`になる

MCPサーバーが、許可していないアドレスからの接続を拒否しています。USB経由なら`localhost`でつないでください。Wi-Fiでつなぐ場合は[セットアップ](setup.md#wi-fiでつなぐ任意)の手順で、ボードのアドレスを許可してください。

## マトリクスに日本語が出ない

LEDマトリクスのフォントは英数字（ASCII）だけです。日本語はローマ字に直して表示されます。ひらがなを表示したい場合は、`matrix_draw`で1文字ずつドット絵として描く方法があります。

## ログを見たい

Python側（MCPツールのエラーや`print`の出力）:

```bash
scripts/board.sh 'arduino-app-cli app logs user:claude-bridge --tail 50'
```

マイコン側（スケッチの`Monitor.println`の出力）。終わらないので`timeout`で区切ります:

```bash
timeout 10 scripts/board.sh 'timeout 8 arduino-app-cli monitor'
```
