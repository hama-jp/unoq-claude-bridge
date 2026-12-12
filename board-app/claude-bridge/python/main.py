"""claude-bridge: an MCP server running on the Arduino UNO Q.

Claude Code connects to this server over Streamable HTTP (port 7100) and each
tool forwards the request to the MCU sketch through the Arduino Bridge.
"""

import math
import threading
import unicodedata

from arduino.app_utils import App, Bridge
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

PORT = 7100
ROWS, COLS = 8, 13

COLORS = {
    "off": (False, False, False),
    "red": (True, False, False),
    "green": (False, True, False),
    "blue": (False, False, True),
    "yellow": (True, True, False),
    "cyan": (False, True, True),
    "magenta": (True, False, True),
    "white": (True, True, True),
}

# 現在の表示状態。MCUからは読み出せないので、Python側で覚えておく
state = {"matrix": "clear", "leds": {"3": "off", "4": "off"}}

mcp = FastMCP(
    "unoq",
    instructions=(
        "Controls an Arduino UNO Q board: a 13x8 single-color LED matrix, two RGB LEDs "
        "(LED3, LED4), analog pins A0-A5, digital pins D0-D13 and an optional Modulino Thermo."
    ),
    host="0.0.0.0",
    port=PORT,
    # USB経由（adb forward）ではHostがlocalhostになる。Wi-Fiで使う場合はボードのIPやホスト名を足す
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["localhost:*", "127.0.0.1:*"],
        allowed_origins=["http://localhost:*", "http://127.0.0.1:*"],
    ),
)


def _to_ascii(text: str) -> str:
    """Convert text to printable ASCII, since the matrix font only covers ASCII."""
    # 全角英数はNFKCで半角に寄せ、それでも残る文字（日本語など）は落とす
    normalized = unicodedata.normalize("NFKC", text)
    return "".join(ch for ch in normalized if 32 <= ord(ch) < 127)


def _finite_or_none(value: object) -> float | None:
    if isinstance(value, (int, float)) and math.isfinite(value):
        return round(float(value), 2)
    return None


@mcp.tool()
def board_status() -> dict:
    """Return MCU uptime, whether a Modulino Thermo is connected, and what is currently shown."""
    return {
        "mcu_uptime_s": round(Bridge.call("uptime_ms") / 1000, 1),
        "modulino_thermo": bool(Bridge.call("thermo_available")),
        "state": state,
    }


@mcp.tool()
def matrix_scroll_text(text: str, speed_ms: int = 60, repeat: int = 1) -> dict:
    """Scroll text across the 13x8 LED matrix.

    Only ASCII can be displayed: full-width letters are converted and other characters
    (such as Japanese) are dropped, so romanize Japanese before calling.

    Args:
        text: Text to scroll.
        speed_ms: Milliseconds per one-column step, 10-500. Smaller is faster.
        repeat: How many times to scroll. 0 keeps scrolling until another matrix tool is called.
    """
    shown = _to_ascii(text)
    if not shown.strip():
        return {"ok": False, "error": "No displayable ASCII characters. Romanize the text first."}
    Bridge.call("matrix_text", shown, int(speed_ms), int(repeat))
    state["matrix"] = f"text: {shown}"
    return {"ok": True, "displayed": shown, "dropped_characters": len(shown) != len(text)}


@mcp.tool()
def matrix_draw(rows: list[str]) -> dict:
    """Draw a still 13x8 picture on the LED matrix.

    Args:
        rows: Exactly 8 strings (top to bottom), each 13 characters of '1' (on) or '0' (off).
    """
    if len(rows) != ROWS or any(len(r) != COLS or set(r) - {"0", "1"} for r in rows):
        return {"ok": False, "error": f"rows must be {ROWS} strings of {COLS} '0'/'1' characters"}
    Bridge.call("matrix_bitmap", "".join(rows))
    state["matrix"] = "bitmap:\n" + "\n".join(rows)
    return {"ok": True}


@mcp.tool()
def matrix_clear() -> dict:
    """Turn off the whole LED matrix and stop any scrolling text."""
    Bridge.call("matrix_clear")
    state["matrix"] = "clear"
    return {"ok": True}


@mcp.tool()
def set_led(led: int, color: str) -> dict:
    """Set the color of an on-board RGB LED.

    Args:
        led: 3 or 4 (the two RGB LEDs on the board).
        color: off, red, green, blue, yellow, cyan, magenta or white.
    """
    color = color.lower()
    if led not in (3, 4) or color not in COLORS:
        return {"ok": False, "error": f"led must be 3 or 4, color one of {list(COLORS)}"}
    Bridge.call("set_led", led, *COLORS[color])
    state["leds"][str(led)] = color
    return {"ok": True}


@mcp.tool()
def read_analog(pin: int) -> dict:
    """Read analog pin A0-A5. Returns raw 0-1023 and a 0-1 ratio. Unconnected pins read noise.

    Args:
        pin: 0-5 for A0-A5.
    """
    if not 0 <= pin <= 5:
        return {"ok": False, "error": "pin must be 0-5"}
    raw = Bridge.call("analog_read", pin)
    return {"ok": True, "pin": f"A{pin}", "raw": raw, "ratio": round(raw / 1023, 3)}


@mcp.tool()
def read_digital(pin: int) -> dict:
    """Read digital pin D0-D13 as 0 or 1. The pin is switched to INPUT mode.

    Args:
        pin: 0-13 for D0-D13.
    """
    if not 0 <= pin <= 13:
        return {"ok": False, "error": "pin must be 0-13"}
    return {"ok": True, "pin": f"D{pin}", "value": Bridge.call("digital_read", pin)}


@mcp.tool()
def read_sensors() -> dict:
    """Read all analog pins A0-A5 and, if connected, Modulino Thermo temperature and humidity."""
    thermo = None
    if Bridge.call("thermo_available"):
        thermo = {
            "temperature_c": _finite_or_none(Bridge.call("read_temperature")),
            "humidity_pct": _finite_or_none(Bridge.call("read_humidity")),
        }
    return {
        "analog_raw": {f"A{i}": Bridge.call("analog_read", i) for i in range(6)},
        "modulino_thermo": thermo,
    }


# App.run()がメインスレッドを使うため、MCPサーバーは別スレッドで動かす
threading.Thread(target=mcp.run, kwargs={"transport": "streamable-http"}, daemon=True).start()
print(f"MCP server listening on :{PORT}/mcp")

App.run()
