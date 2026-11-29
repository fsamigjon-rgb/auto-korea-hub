# AUTO KOREA HUB — sozlamalar
# Faqat shu faylni o'zgartirasiz, bot.py ga tegish shart emas.

# @BotFather bergan token
BOT_TOKEN = "BU_YERGA_TOKEN"

# Adminlar Telegram ID raqami (botga /id yozsangiz ko'rsatadi)
# Bir nechta bo'lsa: [111111111, 222222222]
ADMIN_IDS = []

# Menejer username (@ belgisiz)
MANAGER_USERNAME = ""

# Yangi mashina avtomatik kanalga ham chiqsin desangiz: "@kanal_nomi"
# (bot kanalda admin bo'lishi kerak). Kerak bo'lmasa bo'sh qoldiring.
CHANNEL_ID = ""

# Internet bo'lmay kurs olinmasa ishlatiladigan zaxira kurs (1 USD = ? KRW)
FALLBACK_RATE = 1350

# Pastdagi eski «Katalog / Qidiruv» (Mini App) tugmasi qolsinmi?
# False = olib tashlanadi (tavsiya: u eski, qo'lda yozilgan 2 ta mashinani ko'rsatadi)
KEEP_MINI_APP_BUTTON = False

# Veb-katalog (Mini App). Yoqilgan bo'lsa bot o'zi cloudflared tunnel ochadi (pkg install cloudflared).
MINIAPP = True
# MINIAPP_PORT = 8080
# O'z domeningiz bo'lsa (doimiy manzil): PUBLIC_URL = "https://katalog.sizning-domen.uz"

# Mijozlar Encar'dan qidirganda ko'rinadigan narxga ustama, foizda (0 = Encar narxi o'zgarmaydi).
# Masalan 8 = narx 8% qimmat ko'rinadi (sizning foydangiz). Mashina narxlari faqat ko'rsatish uchun.
ES_MARKUP_PCT = 0
