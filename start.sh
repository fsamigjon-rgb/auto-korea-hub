#!/usr/bin/env bash
# AUTO KOREA HUB — 24 soat ishlatish. Ishga tushirish:  bash start.sh
cd "$(dirname "$0")" || exit 1
termux-wake-lock 2>/dev/null      # telefon uxlab qolsa ham bot ishlaydi
while true; do
  python bot.py
  [ $? -eq 1 ] && break           # token xato bo'lsa to'xtaydi
  echo "Bot to'xtadi — 5 soniyadan keyin qayta ishga tushadi (to'xtatish: Ctrl+C)"
  sleep 5
done
