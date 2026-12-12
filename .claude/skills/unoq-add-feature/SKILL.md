---
name: unoq-add-feature
description: Add a new capability to the claude-bridge MCP server on the Arduino UNO Q (e.g. buzzer, servo, new sensor, matrix animation) - a sketch Bridge function plus an MCP tool - then deploy and verify it. Use when the user wants Claude Code to control or read something new on the board.
---

# claude-bridgeに機能を足す

1つの機能は2か所に足す。スケッチ（MCUで実際に動かす）とMCPツール（Claude Codeから呼ぶ入口）。

## 0. 調べる
- 部品、つなぐピン、必要なライブラリを決める。配線と電圧をユーザーと確認する。
- ボード上の公式サンプルに実例がないか探す:
  ```bash
  scripts/board.sh 'grep -rl "<キーワード>" /var/lib/arduino-app-cli/examples | head'
  ```
- ライブラリが要る場合は、サンプルの`sketch.yaml`から`libraries`を依存も含めて写す。

## 1. スケッチ（`board-app/claude-bridge/sketch/sketch.ino`）
```cpp
bool buzzer(int freq, int ms) {
  if (freq < 100 || freq > 5000) return false;
  tone(D3, freq, ms);  // toneは非同期なのでハンドラ内で呼んでよい
  return true;
}
// setup()の中
Bridge.provide("buzzer", buzzer);
```
- 引数・戻り値は`String`/`int`/`float`/`bool`にする。
- **すぐ終わる処理だけをハンドラで行う。** 待ちやアニメーションがあるなら、`matrix_text`と同じく要求を変数に積んで`loop()`で処理し、共有変数は`cmdMutex`で守る。
- 無効な引数には`false`や`-1`を返す。

## 2. MCPツール（`board-app/claude-bridge/python/main.py`）
```python
@mcp.tool()
def play_tone(freq_hz: int, duration_ms: int = 200) -> dict:
    """Play a tone on the piezo buzzer connected to D3.

    Args:
        freq_hz: Frequency in Hz, 100-5000.
        duration_ms: Length of the tone in milliseconds.
    """
    ok = Bridge.call("buzzer", freq_hz, duration_ms)
    return {"ok": bool(ok)}
```
- docstringは英語。Claudeが正しく呼べるよう、何がどこにつながっているかと引数の範囲を書く。
- 返り値はJSONにできるdictにする。`NaN`は`None`に直す（`_finite_or_none`）。

## 3. 確認
1. `/unoq-deploy`でデプロイする。
2. Claude Codeで`/mcp`から`unoq`を再接続するようユーザーに頼み、新しいツールを呼んで実機の反応を確認してもらう。
3. `uvx ruff format --line-length 120 board-app`と`uvx ruff check --line-length 120 board-app`を通す。
4. `README.md`のツール表と`docs/`の該当箇所を更新する。
