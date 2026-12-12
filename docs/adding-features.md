# 機能の足し方

自分の部品（ブザー、サーボ、センサーなど）をClaude Codeから動かせるようにする手順です。触るファイルは2つだけです。

1. `board-app/claude-bridge/sketch/sketch.ino`: マイコンで部品を動かす関数
2. `board-app/claude-bridge/python/main.py`: Claude Codeから呼ぶMCPツール

Claude Codeに「D3につないだ圧電ブザーを鳴らせるようにして」と頼めば、`/unoq-add-feature`スキルに沿ってこの手順を進めてくれます。ここでは中身を説明します。

## 例: 圧電ブザーを鳴らす

D3とGNDに圧電ブザーをつないだとします。

### 1. スケッチに関数を足す

```cpp
// Bridgeから呼ばれる関数。toneは鳴らし始めるとすぐ戻るので、ここで呼んでよい
bool buzzer(int freq, int ms) {
  if (freq < 100 || freq > 5000) {
    return false;
  }
  tone(D3, freq, ms);
  return true;
}
```

`setup()`の中で公開します。

```cpp
Bridge.provide("buzzer", buzzer);
```

ポイントは次の3つです。

- 引数と戻り値は`String`、`int`、`float`、`bool`などの単純な型にする
- すぐ終わる処理だけを書く。待ちが必要な処理（メロディを順番に鳴らすなど）は、`matrix_text`のように要求を変数に積んで`loop()`で処理する
- おかしな引数には`false`を返す。Python側でエラーとして扱える

### 2. MCPツールを足す

```python
@mcp.tool()
def play_tone(freq_hz: int, duration_ms: int = 200) -> dict:
    """Play a tone on the piezo buzzer connected to D3.

    Args:
        freq_hz: Frequency in Hz, 100-5000. 440 is the A note.
        duration_ms: Length of the tone in milliseconds.
    """
    ok = Bridge.call("buzzer", freq_hz, duration_ms)
    return {"ok": bool(ok)}
```

docstringはClaudeがツールを選ぶときの手がかりになります。英語で、次のことを書きます。

- 何がどのピンにつながっているか
- 引数の意味と範囲

### 3. 書き込んで試す

```bash
scripts/deploy.sh
```

Claude Codeで`/mcp`から`unoq`を再接続すると、新しいツールが使えるようになります。「ドレミを鳴らして」と頼んでみてください。

## ライブラリが必要な場合

Modulinoなどライブラリを使う部品は、`sketch/sketch.yaml`の`libraries`に追加します。依存しているライブラリも`dependency:`として並べる必要があります。

ボードの中にある公式サンプルの`sketch.yaml`を写すのが確実です。

```bash
scripts/board.sh 'grep -rl "Modulino" /var/lib/arduino-app-cli/examples --include=sketch.yaml'
```

## Pythonのパッケージが必要な場合

`board-app/claude-bridge/python/requirements.txt`を作ってパッケージを書くと、起動時に自動でインストールされます。`fastapi`、`httpx`、`numpy`など、よく使うものは最初から入っています。

## MCUからPythonへ知らせる

ボタンが押されたときなど、マイコン側からPythonに知らせたいときは`Bridge.notify`を使います。

```cpp
Bridge.notify("on_button", 1);
```

```python
def on_button(pressed: int):
    print("button", pressed)

Bridge.provide("on_button", on_button)
```

MCPのツールはClaude Codeから呼ばれたときだけ動くので、通知の内容は変数に覚えておき、`board_status`などのツールで返すようにします。
