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
Origin: <the dashboard PUBLIC_URL>
Content-Type: application/json

{"district": "Nauryzbay", "force": true}
```

- `district` is optional. If you leave it out, the alert goes to every district.
- `force` is optional and defaults to `false`, which applies the alert rule.

Response:

```json
{"telegram_sent": 2, "push_sent": 0, "skipped": 1, "errors": 0, "removed": 0}
```

`ALERT_API_TOKEN` stays in the server's private `.env` file and is never sent to the browser. Requests must come from the dashboard origin (see the access rule below).

## Telegram demo status API

The dashboard has two protected Telegram demo actions. Both messages are clearly marked `DEMO`, go only to Telegram subscribers, and never trigger browser push.

```http
POST /api/telegram-test
Origin: <the dashboard PUBLIC_URL>
Content-Type: application/json

{"status":"all_clear","district":"Nauryzbay"}
```

`status` must be `all_clear` or `high_risk`. `district` is optional; without it, each subscribed Telegram chat receives the selected status once.

**Access rule.** Both control endpoints require the dashboard's same origin (`PUBLIC_URL` or the direct server origin). From the server machine itself (`http://localhost:8000`, loopback, no proxy headers) no token is needed. Through ngrok the demo default (`ALERT_PUBLIC_TOKEN=off`) also sends with one click. Set `ALERT_PUBLIC_TOKEN=on` in `.env` to require `X-Alert-Token: <ALERT_API_TOKEN>` through any proxy, because any script can forge `Origin`; the dashboard then asks for it once.
