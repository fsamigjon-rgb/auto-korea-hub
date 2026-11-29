# AUTO KOREA HUB

**Telegram bot + Mini App for used-car exporters in Korea**
**한국 중고차 수출업자를 위한 텔레그램 봇 & 미니앱**

A single-developer project: design, backend, frontend and operations. Pure Python 3 standard library (no pip dependencies), runs 24/7 on an Android phone via Termux.

## Features
- Search Encar listings (brand, model, fuel, price filters) with a fallback when filtered queries fail
- Delivered-price calculator with per-country customs formulas (engine size and vehicle age)
- Order tracking with automatic customer notifications
- Encar inspection report lookup (성능점검기록부)
- Admin-approved customer reviews (trust section)
- Seller / buyer / admin roles, lead capture
- Multi-language UI (Uzbek, Russian; Mini App also English and Korean)
- Watchdog that restarts the Cloudflare tunnel when the public URL stops resolving

## Tech stack
Python 3 (stdlib only), SQLite, `ThreadingHTTPServer` REST API, vanilla HTML/JS Mini App, Telegram Bot API (long polling), Cloudflare Tunnel, Termux / Linux.

## Structure
| File | Purpose |
|---|---|
| `bot.py` | Bot, web server, Encar client, cost calculator, tunnel watchdog |
| `webapp/index.html` | Single-file Mini App front-end |
| `config.example.py` | Settings template (copy to `config.py`) |
| `start.sh` / `run24.sh` | Auto-restart loop / one-command 24/7 launcher |
| `update.sh` | Update script that keeps your `config.py` |

## Run
```bash
cp config.example.py config.py   # put your BotFather token and admin ID in it
python3 bot.py
```
`config.py` is git-ignored — never commit your token.

## 한국어 요약
엔카 매물 검색, 국가별 관세를 반영한 도착 비용 계산, 주문 추적 및 고객 알림, 성능점검기록부 조회, 관리자 승인 후기, 다국어 지원을 제공하는 텔레그램 봇과 미니앱입니다. Python 표준 라이브러리만 사용하며 Termux에서 24시간 운영합니다.

## Note
Customs rates in the calculator are approximate and editable at runtime. Verify before relying on them for real quotes.
