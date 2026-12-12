# しくみ

## 全体像

```
┌──────────── Mac ────────────┐        ┌──────────────────── Arduino UNO Q ────────────────────┐
│                             │        │                                                       │
│  Claude Code                │        │  MPU (Qualcomm, Debian Linux)                         │
│     │ MCP (Streamable HTTP) │  USB   │    Docker: python/main.py                             │
│     ▼                       │ (adb)  │      FastMCPサーバー :7100  ── ツールを定義            │
│  localhost:7100 ────────────┼────────┼──>          │                                        │
│                             │        │             │ Bridge (RPC)                           │
└─────────────────────────────┘        │             ▼                                        │
                                       │  MCU (STM32U585, Zephyr)                              │
                                       │    sketch/sketch.ino                                  │
                                       │      LEDマトリクス / RGB LED / A0-A5 / D0-D13 / Qwiic   │
                                       └───────────────────────────────────────────────────────┘
```

UNO Qには2つのチップが載っています。

- **MPU**: Linux（Debian）が動くチップ。Pythonでネットワークや重い処理を担当します。
- **MCU**: Arduinoスケッチが動くマイコン。LEDやピンなど、ハードウェアを直接動かします。

この2つは**Bridge**というRPC（遠隔手続き呼び出し）でつながっています。

## それぞれの役割

### マイコン側: `sketch/sketch.ino`

ハードウェアを動かす関数を書き、`Bridge.provide`でLinux側に公開します。

```cpp
bool set_led(int led, bool r, bool g, bool b) { ... }

void setup() {
  Bridge.begin();
  Bridge.provide("set_led", set_led);
}
```

Bridgeから呼ばれる関数は、通信用の別スレッドで動きます。ここで時間のかかる処理（文字のスクロールなど）をすると、その間ほかの呼び出しが待たされます。そこで`matrix_text`は要求を変数に積むだけですぐに戻り、実際の描画は`loop()`で行います。`loop()`と通信スレッドが同じ変数を触るので、`k_mutex`で排他制御しています。

使うライブラリ（ArduinoGraphics、Modulinoなど）は`sketch/sketch.yaml`に書きます。ビルド時に`arduino-app-cli`が自動で用意します。

### Linux側: `python/main.py`

MCPサーバーです。ボードのPython環境（`python-apps-base`イメージ）には`mcp`パッケージが最初から入っているので、追加インストールなしで動きます。

```python
@mcp.tool()
def set_led(led: int, color: str) -> dict:
    """Set the color of an on-board RGB LED. ..."""
    Bridge.call("set_led", led, *COLORS[color])
    return {"ok": True}
```

ツールの関数名・引数の型・docstringが、そのままClaude Codeに渡るツールの説明になります。Claudeはこの説明を読んで、どのツールをどう呼ぶかを決めます。

Arduinoのアプリは`App.run()`でメインスレッドを使うので、MCPサーバーは別スレッドで起動しています。

### Mac側

Mac側で動いているのは**adb**だけです。`adb forward tcp:7100 tcp:7100`で、Macの`localhost:7100`への接続をUSB経由でボードの7100番ポートに届けています。

Claude Codeは`.mcp.json`の設定を読み、`http://localhost:7100/mcp`にMCPクライアントとして接続します。

## 設計で決めたこと

| 決めたこと | 理由 |
|---|---|
| MCPサーバーをボード上で動かす | ボードのPython環境に`mcp`が入っているので、Mac側に何も足さずに済む。構成要素が減り、機能を足すときに触るファイルも2つで済む |
| 通信はStreamable HTTP | ボードのアプリはDockerコンテナで動くため、Claude Codeからstdioでは起動できない。HTTPなら`.mcp.json`にURLを書くだけでよい |
| 既定はUSB（adb forward） | Wi-FiのIPは環境によって違い、ネットワークにも左右される。USBならケーブル1本で確実につながる |
| ポートは7100 | macOSの7000番はAirPlayレシーバーが使っている。Mac側とボード側を同じ番号にして混乱を減らす |
| DNSリバインディング保護を有効にする | ブラウザ経由で悪意あるページからボードを操作されないよう、`localhost`以外のHostヘッダを拒否する（`421`を返す） |
| 表示できない文字はPython側で落とす | マトリクスのフォントはASCIIのみ。全角英数は半角に直し、それ以外は落としたうえで、落としたことをClaudeに返す |

## リクエストの流れ

「LED3を赤にして」と話しかけたときの流れです。

1. Claude Codeが、ツールの説明から`set_led(led=3, color="red")`を呼ぶと決める
2. MCPのリクエストが`localhost:7100/mcp`に送られ、adb経由でボードに届く
3. `main.py`の`set_led`が`Bridge.call("set_led", 3, True, False, False)`を呼ぶ
4. マイコンの`set_led`が`digitalWrite`でLED3の赤だけを点灯させる（アクティブLOWなのでLOWを出す）
5. 結果`{"ok": true}`が逆の経路でClaude Codeに返る
