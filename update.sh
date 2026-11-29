#!/usr/bin/env bash
# Eng YANGI auto_korea_hub*.zip ni topib o'rnatadi. config.py (token) va baza saqlanadi.
# Ishlatish:  bash ~/auto_korea_hub/update.sh
f=$(ls -t ~/storage/downloads/auto_korea_hub*.zip ~/downloads/auto_korea_hub*.zip 2>/dev/null | head -1)
if [ -z "$f" ]; then echo "Zip topilmadi. Avval yangi zipni telefonga yuklab oling."; exit 1; fi
echo "O'rnatilmoqda: $f ($(date -r "$f" '+%d.%m %H:%M'))"
unzip -o "$f" -x 'auto_korea_hub/config.py' -d ~ >/dev/null && echo "Tayyor. Versiya: $(grep -m1 '^VERSION' ~/auto_korea_hub/bot.py)" \
  && echo "Ishga tushirish (bitta buyruq):  bash ~/auto_korea_hub/run24.sh"
