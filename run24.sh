#!/usr/bin/env bash
# AUTO KOREA HUB — 24/7 ishlatish. Bitta buyruq:   bash ~/auto_korea_hub/run24.sh
#   bash run24.sh          — eski nusxani o'chirib, botni va Mini App'ni orqa fonda ishga tushiradi
#   bash run24.sh install  — yuqoridagi + telefon qayta yoqilganda o'zi ishga tushishini sozlaydi (Termux:Boot kerak)
#   bash run24.sh status   — ishlayaptimi yoki yo'qmi
# Faqat SHU papkadagi jarayonlarga tegadi, boshqa botlaringiz ishlashda davom etadi.
D="${HOME}/auto_korea_hub"
cd "$D" || { echo "Papka topilmadi: $D"; exit 1; }
MODE="$1"

mine() {   # shu papkada ishlayotgan bot/tunnel jarayonlari
  for p in $(pgrep -f "bot.py|start.sh|cloudflared" 2>/dev/null); do
    [ "$p" = "$$" ] && continue
    [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$D" ] && echo "$p"
  done
}

if [ "$MODE" = "status" ]; then
  n=$(mine | wc -l)
  if [ "$n" -gt 0 ]; then echo "✅ AUTO KOREA HUB ishlayapti ($n jarayon)"; else echo "❌ AUTO KOREA HUB ishlamayapti — ishga tushirish: bash ~/auto_korea_hub/run24.sh"; fi
  tail -n 4 bot.log 2>/dev/null
  exit 0
fi

if [ "$MODE" = "install" ]; then
  mkdir -p "$HOME/.termux/boot"
  cat > "$HOME/.termux/boot/auto_korea_hub.sh" <<'B'
#!/data/data/com.termux/files/usr/bin/sh
termux-wake-lock
sleep 25
bash "$HOME/auto_korea_hub/run24.sh" quiet
B
  chmod +x "$HOME/.termux/boot/auto_korea_hub.sh"
  echo "✅ Avtostart yozildi: ~/.termux/boot/auto_korea_hub.sh"
  echo "   Telefon qayta yoqilganda ishlashi uchun Termux:Boot ilovasi (F-Droid) o'rnatilgan va bir marta ochilgan bo'lishi kerak."
fi

# eski nusxalarni (faqat shu papkadagilarni) to'xtatish
for p in $(mine); do kill "$p" 2>/dev/null; done
sleep 2
for p in $(mine); do kill -9 "$p" 2>/dev/null; done

termux-wake-lock 2>/dev/null
# log juda kattalashib ketmasin
if [ -f bot.log ] && [ "$(wc -c < bot.log)" -gt 5000000 ]; then tail -c 1000000 bot.log > bot.log.tmp && mv bot.log.tmp bot.log; fi
before=0; [ -f bot.log ] && before=$(wc -l < bot.log)

nohup bash start.sh >> bot.log 2>&1 < /dev/null &
echo "🚀 Bot ishga tushirildi (orqa fonda — Termux oynasini yopsangiz ham ishlaydi)"
[ "$MODE" = "quiet" ] && exit 0

echo "⏳ Mini App tunneli tayyor bo'lishini kutyapman (1–2 daqiqa)…"
for i in $(seq 1 45); do
  sleep 3
  if tail -n +"$((before+1))" bot.log 2>/dev/null | grep -q "Mini App manzili"; then
    echo "✅ Tayyor:"; tail -n +"$((before+1))" bot.log | grep -E "ishga tushdi|Mini App manzili" | tail -n 2
    echo "👉 Telegramda botga /start yozing va yangi «🌐 Katalog (Mini App)» tugmasini bosing."
    exit 0
  fi
done
echo "⚠️ Tunnel 2 daqiqada tayyor bo'lmadi. Oxirgi log:"; tail -n 6 bot.log
