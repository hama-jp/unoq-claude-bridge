# セットアップ

## 1. ボードの初期設定

Arduino App Labを起動し、UNO QをUSBでつないで初期設定を済ませます。ボードの名前、パスワード、Wi-Fiの設定を聞かれます。

App Labを一度起動すると、`~/Library/Arduino15/packages/arduino/tools/adb/`にadbが展開されます。このプロジェクトのスクリプトは、このadbを自動で見つけて使います。Android SDKのadbや、`PATH`上のadbがあればそちらも使えます。特定のadbを使いたい場合は、環境変数`ADB`にパスを設定してください。

## 2. 接続を確認する

```bash
scripts/board.sh 'arduino-app-cli version'
```

`Arduino App CLI version ...`と表示されれば、MacからUNO QのLinux側に入れています。エラーになる場合は[困ったとき](troubleshooting.md)を見てください。

## 3. ボードに書き込む

```bash
scripts/deploy.sh
```

このスクリプトは次のことを順に行います。

1. `board-app/claude-bridge`をボードの`/home/arduino/ArduinoApps/claude-bridge`にコピーする
2. `arduino-app-cli`でスケッチをビルドしてマイコンに書き込み、Pythonアプリを起動する
3. Macの`localhost:7100`をボードの`7100`番ポートに転送する（`adb forward`）

初回はライブラリの準備とビルドで1〜2分かかります。`✓ App "Claude Bridge" started successfully`と表示されれば成功です。

## 4. Claude Codeからつなぐ

このフォルダでClaude Codeを起動します。

```bash
claude
```

`.mcp.json`に書かれた`unoq`サーバーを使うか聞かれるので、許可します。Claude Codeの中で`/mcp`と入力すると、`unoq`が`connected`になっているか確認できます。

試しに「UNO Qの状態を確認して」と話しかけてみてください。`board_status`ツールが呼ばれ、ボードの稼働時間などが返ってきます。

## USBを抜き差ししたとき

`adb forward`の設定はUSBを抜くと消えます。挿し直したら、ポート転送を張り直してください。

```bash
scripts/connect.sh
```

その後、Claude Codeの`/mcp`から`unoq`を選んで再接続します。

## ボードの電源を入れ直したとき

電源を入れ直すと、アプリは止まった状態で起動します。もう一度`scripts/deploy.sh`を実行するか、起動だけなら次のコマンドを使います（ビルド済みなので数秒で終わります）。

```bash
scripts/board.sh 'arduino-app-cli app start user:claude-bridge' && scripts/connect.sh
```

電源を入れたら毎回`claude-bridge`が立ち上がるようにしたい場合は、ボードの既定アプリに設定します。App Labで別のアプリを既定にしている場合は置き換わるので注意してください（`default none`で解除できます）。

```bash
scripts/board.sh 'arduino-app-cli properties set default user:claude-bridge'
```

## Wi-Fiでつなぐ（任意）

USBの代わりに、同じネットワーク上のWi-Fiでつなぐこともできます。

1. `board-app/claude-bridge/python/main.py`の`allowed_hosts`と`allowed_origins`に、ボードのアドレスを追加します。ボード名が`my-unoq`なら次のようにします。
   ```python
   allowed_hosts=["localhost:*", "127.0.0.1:*", "my-unoq.local:*"],
   allowed_origins=["http://localhost:*", "http://127.0.0.1:*", "http://my-unoq.local:*"],
   ```
2. `scripts/deploy.sh`で書き込み直します。
3. `.mcp.json`の`url`を`http://my-unoq.local:7100/mcp`に変えます。

MCPサーバーには認証がありません。同じネットワークにいる人なら誰でもLEDやセンサーを操作できるので、自宅など信頼できるネットワークだけで使ってください。

## アンインストール

ボードからアプリを消すには、次のコマンドを実行します。

```bash
scripts/board.sh 'arduino-app-cli app stop user:claude-bridge; arduino-app-cli app destroy user:claude-bridge'
```
