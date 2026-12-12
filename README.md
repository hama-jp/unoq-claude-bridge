# unoq-claude-bridge

**Claude Codeに話しかけるだけで、Arduino UNO QのLEDが光り、センサーの値が読める。**

<p align="center">
  <img src="docs/images/hello-matrix.jpg" alt="Claude Codeからの指示でUNO QのLEDマトリクスに「HI」と表示している様子" width="600">
</p>

UNO QのLinux側でMCPサーバーを動かし、Claude Codeから直接つなぐための最小構成です。Mac側にインストールするのはadbだけで、追加のサーバーやPython環境は要りません。

```
あなた: 「LEDマトリクスに Hello を3回流して、終わったらLEDを緑にして」
Claude Code ──MCP──> UNO Q ──> LEDマトリクスに「Hello」が流れ、LEDが緑に光る
```

## できること

| MCPツール | 内容 |
|---|---|
| `matrix_scroll_text` | LEDマトリクス（13×8）に文字を流す。速度と回数を指定できる |
| `matrix_draw` | LEDマトリクスにドット絵を描く |
| `matrix_clear` | LEDマトリクスを消す |
| `set_led` | 基板上のRGB LED（LED3/LED4）を8色で光らせる |
| `read_analog` | アナログピン（A0〜A5）を読む |
| `read_digital` | デジタルピン（D0〜D13）を読む |
| `read_sensors` | A0〜A5をまとめて読む。Modulino Thermoがあれば温度・湿度も |
| `board_status` | ボードの稼働時間と、いまの表示状態 |

このほか、Claude Code用のスキルが4つ入っています。

| スキル | 内容 |
|---|---|
| `/unoq-deploy` | ボードへの書き込みと起動、エラーの読み解き |
| `/unoq-doctor` | つながらないときの診断とログ確認 |
| `/unoq-add-feature` | ブザーやサーボなど、新しい機能をMCPツールとして足す |
| `/unoq-lesson` | 学習モード。課題とヒントを出し、自分で書いたコードを実機で確かめる |

## 必要なもの

- Arduino UNO Q（2GBモデルで確認）
- USB-Cケーブル（データ通信できるもの）
- macOS
- [Claude Code](https://claude.com/claude-code)
- [Arduino App Lab](https://www.arduino.cc/en/software/)（初回セットアップ用。adbも同梱されています）

UNO Qは、App Labで初期設定（ボードの名前やWi-Fiなど）を済ませておいてください。

## クイックスタート

```bash
git clone https://github.com/hama-jp/unoq-claude-bridge.git
```

```bash
cd unoq-claude-bridge
```

ボードに書き込んで起動します（初回はスケッチのビルドに1〜2分かかります）。

```bash
scripts/deploy.sh
```

最後に`Forwarding localhost:7100 -> UNO Q :7100`と表示されれば準備完了です。このフォルダでClaude Codeを起動します。

```bash
claude
```

初回は`.mcp.json`の`unoq`サーバーを使うか聞かれるので、許可してください。あとは話しかけるだけです。

## 話しかけ方の例

- 「UNO Qの状態を確認して」
- 「LEDマトリクスに『Hello YouTube』を3回流して」
- 「マトリクスにニコちゃんマークを描いて」
- 「LED3を赤、LED4を青にして」
- 「A0の値を2秒おきに5回読んで、どう変化したか教えて」（A0に可変抵抗や光センサーをつないで）
- 「今日の東京の天気を調べて、晴れなら太陽の絵をマトリクスに描いて」
- 「学習モードで、LEDを点滅させる課題を出して」

LEDマトリクスで表示できるのは英数字（ASCII）だけです。日本語で頼むと、Claudeがローマ字に直して表示します。

## しくみ

```
Claude Code ──MCP (HTTP)──> localhost:7100 ──adb forward (USB)──> UNO Q
                                                                  ├─ python/main.py    Linux側: MCPツール
                                                                  │       │ Bridge
                                                                  └─ sketch/sketch.ino マイコン側: LED・ピン
```

UNO QにはLinuxが動くチップと、Arduinoスケッチが動くマイコンの2つが載っています。Linux側のPythonがMCPサーバーとしてClaude Codeからの指示を受け、Bridgeという仕組みでマイコン側の関数を呼びます。詳しくは[docs/architecture.md](docs/architecture.md)を見てください。

## ドキュメント

- [セットアップ](docs/setup.md): 準備から動作確認まで。Wi-Fiでつなぐ方法も
- [しくみ](docs/architecture.md): 構成と、それぞれの部分の役割
- [機能の足し方](docs/adding-features.md): 自分の部品をClaude Codeから動かす
- [困ったとき](docs/troubleshooting.md): よくあるトラブルと対処

## フォルダ構成

```
.
├── board-app/claude-bridge/   ボードに書き込むArduino App
│   ├── app.yaml
│   ├── sketch/                マイコン側（C++）
│   └── python/main.py         Linux側（MCPサーバー）
├── scripts/                   デプロイと接続のスクリプト
├── .claude/skills/            Claude Code用スキル
├── .mcp.json                  Claude CodeのMCP接続設定
├── CLAUDE.md                  Claude Codeが読むプロジェクトの説明
└── docs/                      ドキュメント
```

## ライセンス

[MIT](LICENSE)
