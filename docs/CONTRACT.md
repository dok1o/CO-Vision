# Data contract

One JSON object per **district and night**. The model produces it; the dashboard, the bot, the browser alerts and the hardware read it. While the model is being built, everyone works from [`data/mock_risk.json`](../data/mock_risk.json), which follows the same format.

## Risk object

```json
{
  "district": "Nauryzbay",
  "lat": 43.19, "lon": 76.80,
  "device": "open_chamber",
  "night_index": 72,
  "level": "red",
  "window": ["2026-12-06T22:00", "2026-12-07T05:00"],
  "confidence": 0.76,
  "factors": {"draft": 0.6, "thaw": 0.9, "inv": 0.8, "fog": 0, "gust": 0, "frost": 0},
  "what": "Inversion + thaw of +9 °C in 24 h",
  "action": "Don't close the stove damper, ventilate before sleep, test your CO alarm"
}
```

| Field | Type | Meaning |
|---|---|---|
| `district` | string | District key; one of the keys below |
| `lat`, `lon` | number | District point (WGS84) |
| `device` | string | `stove`, `open_chamber` or `closed_chamber` |
| `night_index` | number 0–100 | Maximum hourly index over 20:00–08:00 |
| `level` | string | `green` (0–34), `yellow` (35–59), `red` (60+) |
| `window` | `[start, end]` or `null` | First and last hour with index > 60, local time (Asia/Almaty), ISO `YYYY-MM-DDTHH:MM`; `null` if never above 60 |
| `confidence` | number 0–1 | Share of ensemble scenarios where the night is red |
| `factors` | object | Each factor 0–1: `draft`, `thaw`, `inv`, `fog`, `gust`, `frost` |
| `what` | string | Short English explanation of what is happening |
| `action` | string | Short English advice on what to do |

District keys: `Alatau`, `Almaly`, `Auezov`, `Bostandyk`, `Medeu`, `Nauryzbay`, `Turksib`, `Zhetysu`.

## Model function

```python
# model/index.py
def compute_night(district: str, device: str) -> dict: ...
```

The alert code (`notify/risk.py`) imports this function when it exists and falls back to `data/mock_risk.json` when it does not. You can force the source with the `RISK_SOURCE` environment variable: `auto` (default), `model` or `mock`.

## Alert rule

A scheduled alert is sent only if `level == "red"` **and** `confidence >= 0.6`. A manual send with `force` skips the rule; it is meant for the demo.

## Alert API

The dashboard's **Send alert** button calls the alert server (`web/server.py`) and sends to Telegram subscribers only:

```
POST /api/alert
X-Alert-Token: <ALERT_API_TOKEN from .env>
Content-Type: application/json

{"district": "Nauryzbay", "force": true}
```

- `district` is optional. If you leave it out, the alert goes to every district.
- `force` is optional and defaults to `false`, which applies the alert rule.

Response:

```json
{"telegram_sent": 2, "push_sent": 0, "skipped": 1, "errors": 0, "removed": 0}
```

Python example for Streamlit:

```python
import os, requests
r = requests.post(
    os.getenv("ALERT_API_URL", "http://localhost:8000") + "/api/alert",
    json={"district": district, "force": True},
    headers={"X-Alert-Token": os.getenv("ALERT_API_TOKEN", "")},
    timeout=15,
)
st.success(f"Sent: {r.json()}")
```

## Telegram demo status API

The dashboard has two protected Telegram demo actions. Both messages are clearly marked `DEMO`, go only to Telegram subscribers, and never trigger browser push.

```http
POST /api/telegram-test
X-Alert-Token: <ALERT_API_TOKEN from .env>
Content-Type: application/json

{"status":"all_clear","district":"Nauryzbay"}
```

`status` must be `all_clear` or `high_risk`. `district` is optional; without it, each subscribed Telegram chat receives the selected status once.

**Token rule.** `POST /api/alert` and `POST /api/telegram-test` accept requests without `X-Alert-Token` only from the server machine itself (loopback address, no proxy forwarding headers), so the operator laptop at `http://localhost:8000` sends with one click. Requests through ngrok or any other proxy still need the token.
