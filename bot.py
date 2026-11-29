#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUTO KOREA HUB — Telegram bot
Koreyadagi mashina eksportchilari uchun katalog boti.
Qo'shimcha kutubxona kerak emas: faqat Python 3.8+ (Termux: pkg install python).
Sozlamalar config.py faylida.
"""
import os, sys, re, json, time, html, sqlite3, threading, http.client, urllib.request, urllib.error, urllib.parse, shutil, subprocess, secrets, uuid, logging, csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from logging.handlers import RotatingFileHandler
from collections import deque, defaultdict
from concurrent.futures import ThreadPoolExecutor

import config

BASE = os.path.dirname(os.path.abspath(__file__))
_ct = str(getattr(config, "BOT_TOKEN", "") or "")
# config.py birinchi o'rinda (Termuxdagi boshqa botdan qolgan BOT_TOKEN muhit o'zgaruvchisi ustidan yozib yubormasin)
TOKEN = _ct if (":" in _ct and "BU_YERGA" not in _ct) else (os.environ.get("BOT_TOKEN") or _ct)
ADMIN_IDS = set(int(x) for x in getattr(config, "ADMIN_IDS", []))
MANAGER = getattr(config, "MANAGER_USERNAME", "MuhammadHamza802").lstrip("@")
if not MANAGER or MANAGER.lower().endswith("bot"):      # menejer bot emas, odam akkaunti bo'lishi kerak
    MANAGER = "MuhammadHamza802"
CHANNEL = (getattr(config, "CHANNEL_ID", "") or "").strip()
API_HOST = os.environ.get("TG_API_HOST", "api.telegram.org")
API_TLS = os.environ.get("TG_API_TLS", "1") == "1"
RATE_URL = os.environ.get("AUTOHUB_RATE_URL", "https://open.er-api.com/v6/latest/USD")
PAGE = 8
MAX_PHOTOS = 10
VERSION = "r28-2026-11-12"
MINIAPP = getattr(config, "MINIAPP", True)                        # veb-katalog (Mini App)
MINIAPP_PORT = int(getattr(config, "MINIAPP_PORT", 8080))
CLAIM = {"code": None, "tries": 0}                                # admin bo'lish kodi (admin yo'q bo'lsa)
MINIAPP_HOST = getattr(config, "MINIAPP_HOST", "127.0.0.1")
PUBLIC_URL = (getattr(config, "PUBLIC_URL", "") or "").strip().rstrip("/")   # o'z domeningiz bo'lsa (https://...)
ES_MARKUP = float(getattr(config, "ES_MARKUP_PCT", 0) or 0)       # Encar qidiruvida narxga ustama (%)
ENCAR_API = os.environ.get("ENCAR_API", "https://api.encar.com").rstrip("/")
IMG_BASES = [b.strip().rstrip("/") for b in os.environ.get(
    "ENCAR_IMG_BASES", "https://ci.encar.com,https://ci.encar.com/carpicture,https://img1.encar.com,https://img.encar.com").split(",") if b.strip()]
_UA = "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36"
ENC_HEADERS = {"User-Agent": _UA, "Accept": "application/json, text/plain, */*", "Accept-Language": "ko-KR,ko;q=0.9",
               "Referer": "https://fem.encar.com/", "Origin": "https://fem.encar.com"}
IMG_HEADERS = {"User-Agent": _UA, "Referer": "https://fem.encar.com/", "Accept": "image/avif,image/webp,image/*,*/*;q=0.8"}

log = logging.getLogger("autohub")
log.setLevel(logging.INFO)
_fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%d.%m %H:%M:%S")
_fh = RotatingFileHandler(os.path.join(BASE, "bot.log"), maxBytes=500_000, backupCount=1, encoding="utf-8")
_fh.setFormatter(_fmt); log.addHandler(_fh)
_sh = logging.StreamHandler(); _sh.setFormatter(_fmt); log.addHandler(_sh)

# ───────────────────────── MATNLAR (UZ / RU) ─────────────────────────
L = {
"uz": {
 "b_cars": "🚗 Mashinalar", "b_search": "🔍 Qidiruv", "b_fav": "⭐ Saqlanganlar", "b_sub": "🔔 Obuna",
 "b_calc": "🧮 Kalkulyator", "b_mgr": "📞 Menejer", "b_lang": "🌐 Til / Язык",
 "b_add": "➕ Mashina qo'shish", "b_mine": "📋 Mening mashinalarim", "b_leads": "📥 So'rovlar",
 "b_stats": "📊 Statistika", "b_bc": "📢 Xabar yuborish", "b_sellers": "👥 Sotuvchilar",
 "b_cancel": "❌ Bekor qilish", "b_phone": "📱 Raqamimni yuborish",
 "welcome": "🚗 <b>AUTO KOREA HUB</b>\nKoreyadan mashinalar — to'g'ridan-to'g'ri eksportchilardan.\n\nPastdagi tugmalardan foydalaning yoki model nomini yozing (masalan: <b>K5</b>, <b>Sonata</b>).",
 "menu": "Asosiy menyu 👇", "cancelled": "Bekor qilindi.",
 "f_all": "Barchasi", "t_all": "🚗 Mashinalar", "t_fav": "⭐ Saqlanganlar", "t_mine": "📋 Mashinalar ro'yxati",
 "t_q": "🔍 Qidiruv: «{q}»", "count": "{n} ta", "empty": "Hozircha mashina yo'q.",
 "empty_q": "«{q}» bo'yicha hech narsa topilmadi.\n\n🔔 <b>Obuna</b> bo'limida shu modelni yozib qo'ying — kelishi bilan bot o'zi xabar beradi.",
 "empty_fav": "Saqlangan mashinalar yo'q. Mashina kartasida ⭐ tugmasini bosing.",
 "ask_search": "🔍 Model nomini yozing (masalan: K5, Sonata, Carnival):",
 "q_expired": "Qidiruvni qaytadan yozing.",
 "sold": "🔴 SOTILDI", "cond": "🔧 Holati", "km": "🛣 Yurgani", "views": "👁 Ko'rildi",
 "k_lead": "📩 So'rov qoldirish", "k_fav": "⭐ Saqlash", "k_faved": "⭐ Saqlangan ✓", "k_photos": "🖼 Rasmlar ({n})",
 "k_mgr": "💬 Menejerga yozish", "k_sold": "✅ Sotildi", "k_unsold": "♻️ Sotuvga qaytarish", "k_price": "💰 Narx",
 "k_del": "🗑 O'chirish", "k_yes_del": "Ha, o'chirish", "k_no": "Yo'q",
 "fav_on": "Saqlandi ⭐", "fav_off": "Saqlanganlardan olib tashlandi", "no_car": "Bu mashina endi mavjud emas.",
 "deleted": "🗑 O'chirildi", "no_rights": "Bu amal uchun ruxsat yo'q.",
 "lead_ask": "📩 <b>{car}</b>\n\nMenejer siz bilan bog'lanishi uchun telefon raqamingizni yuboring (pastdagi tugma) yoki raqamni yozing:",
 "lead_ok": "✅ So'rovingiz qabul qilindi! Menejer tez orada siz bilan bog'lanadi.",
 "lead_dup": "Bu mashina bo'yicha so'rovingiz allaqachon yuborilgan. Menejer bog'lanadi ✅",
 "lead_bad": "Telefon raqamni to'g'ri yozing (masalan: +998901234567) yoki pastdagi tugmani bosing.",
 "lead_new": "📥 <b>Yangi so'rov!</b>\n🚗 #{id} {car} — {price}\n👤 {name}\n📞 {phone}",
 "k_write": "💬 Mijozga yozish",
 "mgr": "📞 Menejer: @{u}\nSavolingiz bo'lsa bemalol yozing.",
 "calc_ask": "🧮 Won (₩) summasini yozing.\nMasalan: <b>850</b> (= 850만원 = 8,500,000 ₩) yoki <b>8500000</b>",
 "calc_bad": "Summani raqam bilan yozing. Masalan: 850 yoki 8500000",
 "rate": "Kurs: 1$ = ₩{r:,} ({when})",
 "sub_head": "🔔 <b>Obuna</b>\nModel nomini yozing (masalan: <b>K5</b>). Shu model qo'shilishi bilan bot sizga o'zi xabar beradi.",
 "sub_list": "\n\nObunalaringiz (o'chirish uchun bosing):", "sub_added": "✅ «{k}» — obuna qo'shildi.",
 "sub_max": "Obunalar soni 10 tadan oshmasligi kerak.", "sub_removed": "Obuna o'chirildi",
 "sub_hit": "🔔 Siz kutgan mashina keldi!", "price_drop": "⭐ Saqlagan mashinangiz narxi tushdi: {old} → <b>{new}</b>",
 "add_help": ("➕ <b>Yangi mashina</b>\n\n1️⃣ Rasmlarni yuboring (10 tagacha)\n2️⃣ Ma'lumotni <b>bitta xabarda</b>, har birini yangi qatordan yozing:\n\n"
              "<code>Kia K5 DL3\n2020\n520\npachoq\n85000\nLPG, o'ng tomoni urilgan</code>\n\n"
              "1-qator: model\n2-qator: yili\n3-qator: narxi. <b>520</b> = 520만원 = 5,200,000 ₩\n"
              "4-qator: holati — <b>yengil</b> / <b>pachoq</b> / <b>butun</b>\n5-qator: yurgani, km (ixtiyoriy)\n6-qator: izoh (ixtiyoriy)\n\n"
              "Ma'lumotni rasm tagiga (caption) yozsangiz ham bo'ladi."),
 "add_few": "Kamida 4 qator kerak: model, yil, narx, holat. Namunaga qarang 👆",
 "add_year": "2-qatorda yil noto'g'ri (masalan: 2020).", "add_price": "3-qatorda narx noto'g'ri (masalan: 520 yoki 5200000).",
 "add_dtype": "4-qatorda holatni yozing: yengil / pachoq / butun",
 "add_preview": "👀 <b>Tekshiring:</b>\n\n{card}\n\n🖼 Rasmlar: {n} ta\nRasmlarni yuborib bo'lgach «E'lon qilish»ni bosing. Xato bo'lsa — ma'lumotni qaytadan yozib yuboring.",
 "add_photo_ok": "🖼 Rasm qabul qilindi ({n} ta). Endi ma'lumotni yozing.", "add_need_text": "Avval mashina ma'lumotini yozib yuboring.",
 "k_pub": "✅ E'lon qilish", "pub_ok": "✅ Mashina #{id} e'lon qilindi ({n} ta rasm). Obunachilarga xabar yuborildi: {s} ta.",
 "photo_hint": "Mashina qo'shish uchun avval «➕ Mashina qo'shish» tugmasini bosing.",
 "price_ask": "💰 #{id} uchun yangi narxni yozing (masalan: 480 yoki 4800000):", "price_ok": "✅ Narx yangilandi: {p}",
 "leads_head": "📥 <b>Oxirgi so'rovlar</b>", "leads_empty": "Hozircha so'rovlar yo'q.",
 "stats": ("📊 <b>Statistika</b>\n\n👥 Foydalanuvchilar: {users} (bugun +{users_t})\n🚗 Sotuvda: {active}\n🔴 Sotilgan: {sold}\n"
           "📥 So'rovlar: {leads} (bugun {leads_t})\n👁 Jami ko'rishlar: {views}"),
 "stats_top": "\n\n🔥 <b>Eng ko'p ko'rilgan:</b>",
 "bc_ask": "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yuboring (matn yoki rasm).",
 "bc_confirm": "Yuqoridagi xabar {n} ta foydalanuvchiga yuborilsinmi?", "k_send": "✅ Yuborish",
 "bc_start": "Yuborilmoqda…", "bc_done": "📢 Yuborildi: {ok} ta. Yetib bormadi: {bad} ta.",
 "sellers": ("👥 <b>Sotuvchilar (eksportchilar)</b>\n{list}\n\nQo'shish: <code>/addseller 123456789</code>\nO'chirish: <code>/delseller 123456789</code>\n\n"
             "Sotuvchi ID raqamini bilish uchun u botga <code>/id</code> yozsin."),
 "sellers_none": "— hozircha yo'q —", "seller_added": "✅ Sotuvchi qo'shildi: {id}", "seller_removed": "Sotuvchi o'chirildi: {id}",
 "seller_usage": "ID raqamni yozing. Masalan: /addseller 123456789",
 "seller_hello": "🎉 Siz AUTO KOREA HUB sotuvchisi bo'ldingiz! Endi mashina qo'sha olasiz.",
 "id": "Sizning ID: <code>{id}</code>", "report": "🗓 <b>Kunlik hisobot</b>", "backup": "💾 Zaxira nusxa",
 "b_encar": "🔗 Encar'dan qo'shish", "b_app": "🌐 Katalog (Mini App)", "b_users": "👥 Mijozlar bazasi",
 "el_ok": "✅ So'rovingiz qabul qilindi:\n🚗 <b>{car}</b>\n\nMenejer tez orada siz bilan bog'lanadi. Tezroq bo'lishi uchun telefon raqamingizni yuboring (pastdagi tugma) yoki raqamni yozing:",
 "el_new": "📥 <b>Yangi so'rov (Encar)!</b>\n🚗 {car}\n💵 {price}\n🔗 {link}\n👤 {name}\n📞 {phone}",
 "el_phone": "📞 <b>Mijoz raqam qoldirdi:</b>\n🚗 {car}\n👤 {name}\n📞 {phone}",
 "reg_intro": "👋 Xush kelibsiz! Tanishib olaylik — 3 ta qisqa savol.\n\n<b>1/3.</b> Ismingizni yozing:",
 "reg_user_have": "<b>2/3.</b> Telegram username: <b>@{u}</b>\nTo'g'rimi? Tugmani bosing yoki boshqa username yozing:",
 "reg_user_ask": "<b>2/3.</b> Telegram username'ingizni yozing (masalan: <b>@ali_92</b>).\nUsername yo'q bo'lsa — <b>-</b> yozing:",
 "reg_user_bad": "Username noto'g'ri (lotin harf, raqam va _ ; kamida 5 belgi). Qayta yozing yoki <b>-</b>:",
 "reg_name_bad": "Ismni 2–40 harfda yozing:",
 "reg_phone": "<b>3/3.</b> Telefon raqamingiz — pastdagi tugmani bosing yoki raqamni yozing (+82…):",
 "reg_done": "✅ Rahmat, <b>{n}</b>! Ma'lumotlaringiz saqlandi.",
 "reg_new": "🆕 <b>Yangi mijoz ro'yxatdan o'tdi!</b>\n👤 Ism: {n}\n🔗 Telegram: {u}\n📞 Telefon: {p}\n🆔 {id}",
 "b_skip": "⏭ Keyinroq",
 "u_reg": "\n📝 Ro'yxatdan o'tgan (ism+telefon): <b>{n}</b>",
 "app_open": "🚗 Katalogni ochish uchun pastdagi tugmani bosing:",
 "app_wait": "⏳ Katalog hali tayyor emas. 30 soniyadan keyin yana bosing.",
 "app_upd": "🔄 Katalog yangilandi",
 "b_orders": "📦 Buyurtmalarim",
 "o_none": "Sizda hali buyurtma yo'q.",
 "o_head": "📦 <b>Buyurtmalaringiz</b>\n",
 "o_item": "\n#{id} <b>{car}</b>\n{bar} {st}",
 "o_new_c": "📦 Sizga buyurtma ochildi:\n🚗 <b>{car}</b>\n{bar} {st}",
 "o_upd_c": "📦 Buyurtma holati yangilandi:\n🚗 <b>{car}</b>\n{bar} <b>{st}</b>",
 "o_done_c": "🎉 Mashinangiz yetib keldi! Xizmatimizdan mamnunmisiz? Baho bering:",
 "rv_text": "Rahmat! Qisqa fikringizni yozing (yoki «O'tkazib yuborish» tugmasini bosing):",
 "rv_thanks": "🙏 Rahmat! Fikringiz tekshiruvdan keyin e'lon qilinadi.",
 "rv_skip": "O'tkazib yuborish",
 "u_rep": ("👥 <b>Mijozlar bazasi</b>\n\nJami: <b>{total}</b>  (faol {active}, botni bloklagan {blocked})\n"
           "🆕 Bugun +{t1} · 7 kunda +{t7} · 30 kunda +{t30}\n🟢 Oxirgi 7 kunda faol: {a7}\n📞 Raqam qoldirganlar: {ph}\n"
           "🌐 Til: UZ {uz} / RU {ru}\n📲 Mini App ochilishlari: bugun {v1}, jami {vall}\n📥 So'rovlar: bugun {l1}, jami {lall}"),
 "u_src": "\n\n🔗 <b>Qayerdan kelgan:</b>", "u_recent": "\n\n🕒 <b>Oxirgi qo'shilganlar:</b>", "u_csv": "📥 CSV yuklab olish", "u_csv_cap": "👥 Mijozlar bazasi (CSV)",
 "leads_enc_head": "\n\n<b>🌍 Encar so'rovlari:</b>", "b_esearch": "🌍 Encar'dan qidirish",
 "es_ask": "🌍 Koreya bozoridan (Encar) mashina qidiramiz.\nModelni yozing, xohlasangiz yilini ham:\n<code>Sonata 2020</code>\n<code>Kia K5</code>\n<code>Grandeur 2019-2022</code>",
 "es_wait": "⏳ Encar'dan qidirilmoqda…", "es_none": "😕 «{q}» bo'yicha hech narsa topilmadi. Boshqacha yozib ko'ring (masalan: <code>Hyundai Sonata</code>).",
 "es_fail": "❌ Encar bilan bog'lanib bo'lmadi ({err}). Birozdan keyin qayta urinib ko'ring.",
 "es_hdr": "🌍 <b>Encar: «{q}»</b> — jami {n} ta, ko'rsatilgan {a}–{b}", "es_more": "▶️ Yana ko'rsatish", "es_mgr": "💬 Menejerga yozish",
 "es_add": "➕ Katalogga qo'shish", "es_nokm": "probeg noma'lum", "es_srch": "🌍 Encar'dan qidirish",
 "admin_ok": "✅ Siz admin bo'ldingiz! Endi menyuda «🔗 Encar'dan qo'shish», «➕ Mashina qo'shish», statistika va boshqa tugmalar bor.", "admin_bad": "❌ Kod noto'g'ri.",
 "e_ask": "🔗 Encar'dagi mashina linkini yuboring.\nMasalan: <code>https://fem.encar.com/cars/detail/12345678</code>\n(yoki faqat raqamini: <code>12345678</code>)",
 "e_wait": "⏳ Encar'dan ma'lumot olinmoqda…",
 "e_fail": "❌ Encar'dan olib bo'lmadi ({err}).\nLinkni tekshiring yoki mashinani qo'lda qo'shing: «➕ Mashina qo'shish».",
 "e_dup": "Bu Encar mashinasi allaqachon qo'shilgan (#{id}).",
 "e_preview": ("👀 <b>Encar'dan olindi — tekshiring:</b>\n\n{card}\n\n🖼 Rasmlar: {n} ta\n💵 Encar narxi: <b>{enc}</b>\n\n"
               "✏️ <b>Narxni</b> o'zgartirish: yangi narxni yozing (masalan <b>230</b> = 230만원)\n✏️ <b>Nomni</b> o'zgartirish: yangi nomni yozing\n"
               "📝 Izoh: <code>izoh: matn</code>\n🔧 <b>Holatni</b> pastdagi tugmadan tanlang, so'ng «E'lon qilish»."),
 "e_pick_dtype": "Avval holatni tanlang: Butun / Yengil / Pachoq", "e_need_price": "Avval narxni yozing (masalan: 520 = 520만원)",
 "e_no_photo": "⚠️ Rasmlar olinmadi — rasmlarni o'zingiz yuboring.", "k_encar": "🔗 Encar",
},
"ru": {
 "b_cars": "🚗 Автомобили", "b_search": "🔍 Поиск", "b_fav": "⭐ Избранное", "b_sub": "🔔 Подписка",
 "b_calc": "🧮 Калькулятор", "b_mgr": "📞 Менеджер", "b_lang": "🌐 Язык / Til",
 "b_add": "➕ Добавить авто", "b_mine": "📋 Мои автомобили", "b_leads": "📥 Заявки",
 "b_stats": "📊 Статистика", "b_bc": "📢 Рассылка", "b_sellers": "👥 Продавцы",
 "b_cancel": "❌ Отмена", "b_phone": "📱 Отправить мой номер",
 "welcome": "🚗 <b>AUTO KOREA HUB</b>\nАвтомобили из Кореи — напрямую от экспортёров.\n\nПользуйтесь кнопками ниже или просто напишите модель (например: <b>K5</b>, <b>Sonata</b>).",
 "menu": "Главное меню 👇", "cancelled": "Отменено.",
 "f_all": "Все", "t_all": "🚗 Автомобили", "t_fav": "⭐ Избранное", "t_mine": "📋 Список автомобилей",
 "t_q": "🔍 Поиск: «{q}»", "count": "{n} шт.", "empty": "Пока автомобилей нет.",
 "empty_q": "По запросу «{q}» ничего не найдено.\n\n🔔 Напишите эту модель в разделе <b>Подписка</b> — бот сам сообщит, когда она появится.",
 "empty_fav": "В избранном пусто. Нажмите ⭐ в карточке автомобиля.",
 "ask_search": "🔍 Напишите модель (например: K5, Sonata, Carnival):",
 "q_expired": "Напишите запрос ещё раз.",
 "sold": "🔴 ПРОДАНО", "cond": "🔧 Состояние", "km": "🛣 Пробег", "views": "👁 Просмотров",
 "k_lead": "📩 Оставить заявку", "k_fav": "⭐ В избранное", "k_faved": "⭐ В избранном ✓", "k_photos": "🖼 Фото ({n})",
 "k_mgr": "💬 Написать менеджеру", "k_sold": "✅ Продано", "k_unsold": "♻️ Вернуть в продажу", "k_price": "💰 Цена",
 "k_del": "🗑 Удалить", "k_yes_del": "Да, удалить", "k_no": "Нет",
 "fav_on": "Добавлено в избранное ⭐", "fav_off": "Убрано из избранного", "no_car": "Этого автомобиля больше нет.",
 "deleted": "🗑 Удалено", "no_rights": "Нет прав на это действие.",
 "lead_ask": "📩 <b>{car}</b>\n\nЧтобы менеджер связался с вами, отправьте номер телефона (кнопка ниже) или напишите его:",
 "lead_ok": "✅ Заявка принята! Менеджер скоро свяжется с вами.",
 "lead_dup": "Заявка по этому автомобилю уже отправлена. Менеджер свяжется ✅",
 "lead_bad": "Напишите номер правильно (например: +998901234567) или нажмите кнопку ниже.",
 "lead_new": "📥 <b>Новая заявка!</b>\n🚗 #{id} {car} — {price}\n👤 {name}\n📞 {phone}",
 "k_write": "💬 Написать клиенту",
 "mgr": "📞 Менеджер: @{u}\nПишите, если есть вопросы.",
 "calc_ask": "🧮 Напишите сумму в вонах (₩).\nНапример: <b>850</b> (= 850만원 = 8,500,000 ₩) или <b>8500000</b>",
 "calc_bad": "Напишите сумму цифрами. Например: 850 или 8500000",
 "rate": "Курс: 1$ = ₩{r:,} ({when})",
 "sub_head": "🔔 <b>Подписка</b>\nНапишите модель (например: <b>K5</b>). Как только она появится, бот сам сообщит вам.",
 "sub_list": "\n\nВаши подписки (нажмите, чтобы удалить):", "sub_added": "✅ «{k}» — подписка добавлена.",
 "sub_max": "Можно не больше 10 подписок.", "sub_removed": "Подписка удалена",
 "sub_hit": "🔔 Появился автомобиль, который вы ждали!", "price_drop": "⭐ Цена на автомобиль из избранного снизилась: {old} → <b>{new}</b>",
 "add_help": ("➕ <b>Новый автомобиль</b>\n\n1️⃣ Отправьте фото (до 10)\n2️⃣ Данные — <b>одним сообщением</b>, каждое с новой строки:\n\n"
              "<code>Kia K5 DL3\n2020\n520\nбитая\n85000\nLPG, удар в правую сторону</code>\n\n"
              "1 строка: модель\n2 строка: год\n3 строка: цена. <b>520</b> = 520만원 = 5,200,000 ₩\n"
              "4 строка: состояние — <b>легкая</b> / <b>битая</b> / <b>целая</b>\n5 строка: пробег, км (необязательно)\n6 строка: описание (необязательно)\n\n"
              "Данные можно написать и в подписи к фото."),
 "add_few": "Нужно минимум 4 строки: модель, год, цена, состояние. Смотрите пример 👆",
 "add_year": "Во 2 строке неверный год (например: 2020).", "add_price": "В 3 строке неверная цена (например: 520 или 5200000).",
 "add_dtype": "В 4 строке укажите состояние: легкая / битая / целая",
 "add_preview": "👀 <b>Проверьте:</b>\n\n{card}\n\n🖼 Фото: {n} шт.\nКогда все фото отправлены — нажмите «Опубликовать». Если ошибка — отправьте данные заново.",
 "add_photo_ok": "🖼 Фото принято ({n} шт.). Теперь напишите данные.", "add_need_text": "Сначала отправьте данные автомобиля.",
 "k_pub": "✅ Опубликовать", "pub_ok": "✅ Автомобиль #{id} опубликован ({n} фото). Уведомлено подписчиков: {s}.",
 "photo_hint": "Чтобы добавить авто, сначала нажмите «➕ Добавить авто».",
 "price_ask": "💰 Напишите новую цену для #{id} (например: 480 или 4800000):", "price_ok": "✅ Цена обновлена: {p}",
 "leads_head": "📥 <b>Последние заявки</b>", "leads_empty": "Заявок пока нет.",
 "stats": ("📊 <b>Статистика</b>\n\n👥 Пользователи: {users} (сегодня +{users_t})\n🚗 В продаже: {active}\n🔴 Продано: {sold}\n"
           "📥 Заявки: {leads} (сегодня {leads_t})\n👁 Всего просмотров: {views}"),
 "stats_top": "\n\n🔥 <b>Самые просматриваемые:</b>",
 "bc_ask": "📢 Отправьте сообщение для рассылки всем пользователям (текст или фото).",
 "bc_confirm": "Отправить сообщение выше {n} пользователям?", "k_send": "✅ Отправить",
 "bc_start": "Отправляется…", "bc_done": "📢 Отправлено: {ok}. Не доставлено: {bad}.",
 "sellers": ("👥 <b>Продавцы (экспортёры)</b>\n{list}\n\nДобавить: <code>/addseller 123456789</code>\nУдалить: <code>/delseller 123456789</code>\n\n"
             "Чтобы узнать ID, продавец должен написать боту <code>/id</code>."),
 "sellers_none": "— пока нет —", "seller_added": "✅ Продавец добавлен: {id}", "seller_removed": "Продавец удалён: {id}",
 "seller_usage": "Укажите ID. Например: /addseller 123456789",
 "seller_hello": "🎉 Вы стали продавцом AUTO KOREA HUB! Теперь вы можете добавлять автомобили.",
 "id": "Ваш ID: <code>{id}</code>", "report": "🗓 <b>Отчёт за день</b>", "backup": "💾 Резервная копия",
 "b_encar": "🔗 Добавить с Encar", "b_app": "🌐 Каталог (Mini App)", "b_users": "👥 База клиентов",
 "el_ok": "✅ Заявка принята:\n🚗 <b>{car}</b>\n\nМенеджер скоро свяжется с вами. Чтобы быстрее, отправьте номер телефона (кнопка ниже) или напишите его:",
 "el_new": "📥 <b>Новая заявка (Encar)!</b>\n🚗 {car}\n💵 {price}\n🔗 {link}\n👤 {name}\n📞 {phone}",
 "el_phone": "📞 <b>Клиент оставил номер:</b>\n🚗 {car}\n👤 {name}\n📞 {phone}",
 "reg_intro": "👋 Добро пожаловать! Давайте познакомимся — 3 коротких вопроса.\n\n<b>1/3.</b> Напишите ваше имя:",
 "reg_user_have": "<b>2/3.</b> Ваш Telegram username: <b>@{u}</b>\nВерно? Нажмите кнопку или напишите другой:",
 "reg_user_ask": "<b>2/3.</b> Напишите ваш Telegram username (например: <b>@ali_92</b>).\nЕсли username нет — напишите <b>-</b>:",
 "reg_user_bad": "Username неверный (латиница, цифры и _ ; минимум 5 символов). Напишите ещё раз или <b>-</b>:",
 "reg_name_bad": "Напишите имя (2–40 символов):",
 "reg_phone": "<b>3/3.</b> Ваш телефон — нажмите кнопку ниже или напишите номер (+82…):",
 "reg_done": "✅ Спасибо, <b>{n}</b>! Данные сохранены.",
 "reg_new": "🆕 <b>Новый клиент зарегистрировался!</b>\n👤 Имя: {n}\n🔗 Telegram: {u}\n📞 Телефон: {p}\n🆔 {id}",
 "b_skip": "⏭ Позже",
 "u_reg": "\n📝 Зарегистрировано (имя+телефон): <b>{n}</b>",
 "app_open": "🚗 Нажмите кнопку ниже, чтобы открыть каталог:",
 "app_wait": "⏳ Каталог ещё не готов. Нажмите снова через 30 секунд.",
 "app_upd": "🔄 Каталог обновлён",
 "b_orders": "📦 Мои заказы",
 "o_none": "У вас пока нет заказов.",
 "o_head": "📦 <b>Ваши заказы</b>\n",
 "o_item": "\n#{id} <b>{car}</b>\n{bar} {st}",
 "o_new_c": "📦 Вам открыт заказ:\n🚗 <b>{car}</b>\n{bar} {st}",
 "o_upd_c": "📦 Статус заказа обновлён:\n🚗 <b>{car}</b>\n{bar} <b>{st}</b>",
 "o_done_c": "🎉 Ваш автомобиль прибыл! Довольны нашей работой? Поставьте оценку:",
 "rv_text": "Спасибо! Напишите короткий отзыв (или нажмите «Пропустить»):",
 "rv_thanks": "🙏 Спасибо! Отзыв будет опубликован после проверки.",
 "rv_skip": "Пропустить",
 "u_rep": ("👥 <b>База клиентов</b>\n\nВсего: <b>{total}</b>  (активных {active}, заблокировали бота {blocked})\n"
           "🆕 Сегодня +{t1} · за 7 дней +{t7} · за 30 дней +{t30}\n🟢 Активны за 7 дней: {a7}\n📞 Оставили номер: {ph}\n"
           "🌐 Язык: UZ {uz} / RU {ru}\n📲 Открытий Mini App: сегодня {v1}, всего {vall}\n📥 Заявки: сегодня {l1}, всего {lall}"),
 "u_src": "\n\n🔗 <b>Откуда пришли:</b>", "u_recent": "\n\n🕒 <b>Последние:</b>", "u_csv": "📥 Скачать CSV", "u_csv_cap": "👥 База клиентов (CSV)",
 "leads_enc_head": "\n\n<b>🌍 Заявки с Encar:</b>", "b_esearch": "🌍 Поиск на Encar",
 "es_ask": "🌍 Ищем авто на корейском рынке (Encar).\nНапишите модель и, если нужно, год:\n<code>Sonata 2020</code>\n<code>Kia K5</code>\n<code>Grandeur 2019-2022</code>",
 "es_wait": "⏳ Ищу на Encar…", "es_none": "😕 По запросу «{q}» ничего не найдено. Попробуйте иначе (например: <code>Hyundai Sonata</code>).",
 "es_fail": "❌ Не удалось связаться с Encar ({err}). Попробуйте позже.",
 "es_hdr": "🌍 <b>Encar: «{q}»</b> — всего {n}, показано {a}–{b}", "es_more": "▶️ Показать ещё", "es_mgr": "💬 Написать менеджеру",
 "es_add": "➕ Добавить в каталог", "es_nokm": "пробег неизвестен", "es_srch": "🌍 Искать на Encar",
 "admin_ok": "✅ Вы стали админом! Теперь в меню есть «🔗 Добавить с Encar», «➕ Добавить авто», статистика и другие кнопки.", "admin_bad": "❌ Неверный код.",
 "e_ask": "🔗 Отправьте ссылку на автомобиль с Encar.\nНапример: <code>https://fem.encar.com/cars/detail/12345678</code>\n(или только номер: <code>12345678</code>)",
 "e_wait": "⏳ Получаю данные с Encar…",
 "e_fail": "❌ Не удалось получить данные с Encar ({err}).\nПроверьте ссылку или добавьте автомобиль вручную: «➕ Добавить авто».",
 "e_dup": "Этот автомобиль с Encar уже добавлен (#{id}).",
 "e_preview": ("👀 <b>Получено с Encar — проверьте:</b>\n\n{card}\n\n🖼 Фото: {n} шт.\n💵 Цена на Encar: <b>{enc}</b>\n\n"
               "✏️ Изменить <b>цену</b>: напишите новую цену (например <b>230</b> = 230만원)\n✏️ Изменить <b>название</b>: напишите новое название\n"
               "📝 Описание: <code>izoh: текст</code>\n🔧 Выберите <b>состояние</b> кнопкой ниже, затем «Опубликовать»."),
 "e_pick_dtype": "Сначала выберите состояние: Целая / Лёгкая / Битая", "e_need_price": "Сначала напишите цену (например: 520 = 520만원)",
 "e_no_photo": "⚠️ Фото не получены — отправьте фото сами.", "k_encar": "🔗 Encar",
},
}
DT = {
 "yengil": {"uz": "Yengil shikast", "ru": "Лёгкое повреждение"},
 "pachoq": {"uz": "Pachoq / Avariyniy", "ru": "Битая / Аварийная"},
 "butun":  {"uz": "Butun (shikastsiz)", "ru": "Целая (без повреждений)"},
}
DT_WORDS = {
 "yengil": ("yengil", "engil", "легк", "лёгк", "1"),
 "pachoq": ("pachoq", "avari", "urilgan", "бит", "авари", "2"),
 "butun":  ("butun", "toza", "shikastsiz", "цел", "чист", "3"),
}
DT_SHORT = {"butun": ("Butun", "Целая"), "yengil": ("Yengil", "Лёгкая"), "pachoq": ("Pachoq", "Битая")}
FUEL = {"gasoline": ("Benzin", "Бензин"), "diesel": ("Dizel", "Дизель"), "lpg": ("Gaz (LPG)", "Газ (LPG)"), "hybrid": ("Gibrid", "Гибрид"),
        "phev": ("Plug-in gibrid", "Плагин-гибрид"), "electric": ("Elektro", "Электро"), "hydrogen": ("Vodorod", "Водород")}
TRANS = {"auto": ("Avtomat", "Автомат"), "manual": ("Mexanika", "Механика"), "cvt": ("Variator (CVT)", "Вариатор (CVT)"), "dct": ("Robot (DCT)", "Робот (DCT)")}
COLOR = {"white": ("Oq", "Белый"), "pearl": ("Marvarid", "Жемчужный"), "black": ("Qora", "Чёрный"), "gray": ("Kulrang", "Серый"),
         "silver": ("Kumush", "Серебристый"), "blue": ("Ko'k", "Синий"), "red": ("Qizil", "Красный"), "brown": ("Jigarrang", "Коричневый"),
         "green": ("Yashil", "Зелёный"), "beige": ("Bej", "Бежевый"), "gold": ("Tilla rang", "Золотистый"), "orange": ("To'q sariq", "Оранжевый"),
         "yellow": ("Sariq", "Жёлтый"), "purple": ("Binafsha", "Фиолетовый"), "pink": ("Pushti", "Розовый")}
KO = {
    # brendlar
    "쉐보레(GM대우)": "Chevrolet", "르노코리아(삼성)": "Renault Korea", "KG모빌리티(쌍용)": "KG Mobility", "현대": "Hyundai", "기아": "Kia",
    "제네시스": "Genesis", "쉐보레": "Chevrolet", "르노삼성": "Renault Samsung", "KG모빌리티": "KG Mobility", "쌍용": "SsangYong", "삼성": "Samsung",
    "대우": "Daewoo", "벤츠": "Mercedes-Benz", "아우디": "Audi", "폭스바겐": "Volkswagen", "볼보": "Volvo", "렉서스": "Lexus", "도요타": "Toyota",
    "토요타": "Toyota", "혼다": "Honda", "닛산": "Nissan", "인피니티": "Infiniti", "테슬라": "Tesla", "포르쉐": "Porsche", "미니": "MINI",
    "랜드로버": "Land Rover", "지프": "Jeep", "포드": "Ford", "링컨": "Lincoln", "캐딜락": "Cadillac", "푸조": "Peugeot", "시트로엥": "Citroen",
    "마세라티": "Maserati", "재규어": "Jaguar", "폴스타": "Polestar", "페라리": "Ferrari", "람보르기니": "Lamborghini", "벤틀리": "Bentley",
    "롤스로이스": "Rolls-Royce", "맥라렌": "McLaren", "크라이슬러": "Chrysler", "닷지": "Dodge", "스바루": "Subaru", "마쯔다": "Mazda",
    "마즈다": "Mazda", "미쓰비시": "Mitsubishi", "스마트": "Smart",
    # modellar
    "쏘나타": "Sonata", "아반떼": "Avante", "그랜저": "Grandeur", "싼타페": "Santa Fe", "투싼": "Tucson", "팰리세이드": "Palisade", "코나": "Kona",
    "베뉴": "Venue", "스타리아": "Staria", "스타렉스": "Starex", "포터": "Porter", "캐스퍼": "Casper", "아이오닉": "Ioniq", "넥쏘": "Nexo",
    "벨로스터": "Veloster", "맥스크루즈": "Maxcruz", "쏘렌토": "Sorento", "스포티지": "Sportage", "카니발": "Carnival", "셀토스": "Seltos",
    "쏘울": "Soul", "모닝": "Morning", "레이": "Ray", "니로": "Niro", "모하비": "Mohave", "스토닉": "Stonic", "봉고": "Bongo", "카렌스": "Carens",
    "프라이드": "Pride", "스팅어": "Stinger", "옵티마": "Optima", "스파크": "Spark", "말리부": "Malibu", "트랙스": "Trax",
    "트레일블레이저": "Trailblazer", "이쿼녹스": "Equinox", "볼트": "Bolt", "임팔라": "Impala", "올란도": "Orlando", "크루즈": "Cruze",
    "티볼리": "Tivoli", "렉스턴": "Rexton", "코란도": "Korando", "토레스": "Torres", "액티언": "Actyon", "무쏘": "Musso", "체어맨": "Chairman",
    "클래스": "Class", "시리즈": "Series", "더 뉴": "", "디 올 뉴": "", "올 뉴": "", "디 엣지": "The Edge",
    "뉴 라이즈": "New Rise", "신형": "", "페이스리프트": "Facelift", "하이브리드": "Hybrid", "일렉트릭": "Electric", "전기차": "EV",
}
KO_KEYS = sorted(KO, key=len, reverse=True)


def ko_tr(text):
    text = str(text or "")
    for k in KO_KEYS:
        if k in text:
            text = text.replace(k, KO[k])
    text = re.sub(r"(\d+)세대", r"Gen \1", text)
    return re.sub(r"\s+", " ", text.replace("(", " ").replace(")", " ")).strip()


BTN = {v: k for lang in L.values() for k, v in lang.items() if k.startswith("b_")}


def t(lang, key, **kw):
    s = L.get(lang, L["uz"])[key]
    return s.format(**kw) if kw else s


def esc(s):
    return html.escape(str(s or ""), quote=False)


# ───────────────────────── BAZA ─────────────────────────
DB_PATH = os.path.join(BASE, "autohub.db")
_db = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
_db.row_factory = sqlite3.Row
_dblock = threading.RLock()
_db.executescript("""
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, username TEXT, lang TEXT, phone TEXT,
  joined INTEGER, blocked INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS sellers(id INTEGER PRIMARY KEY, added INTEGER);
CREATE TABLE IF NOT EXISTS cars(id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER, title TEXT, year INTEGER,
  price INTEGER, dtype TEXT, km INTEGER, note TEXT, photos TEXT, search TEXT, status TEXT DEFAULT 'active',
  views INTEGER DEFAULT 0, created INTEGER);
CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY AUTOINCREMENT, car_id INTEGER, user_id INTEGER, phone TEXT, created INTEGER);
CREATE TABLE IF NOT EXISTS eleads(id INTEGER PRIMARY KEY AUTOINCREMENT, enc_id INTEGER, title TEXT, price INTEGER,
  user_id INTEGER, phone TEXT, created INTEGER);
CREATE TABLE IF NOT EXISTS favs(user_id INTEGER, car_id INTEGER, PRIMARY KEY(user_id, car_id));
CREATE TABLE IF NOT EXISTS subs(user_id INTEGER, keyword TEXT, PRIMARY KEY(user_id, keyword));
CREATE TABLE IF NOT EXISTS kv(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, title TEXT, status INTEGER DEFAULT 1,
  note TEXT, created INTEGER, updated INTEGER, review_asked INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, user_id INTEGER, rating INTEGER,
  text TEXT, approved INTEGER DEFAULT 0, created INTEGER);
CREATE INDEX IF NOT EXISTS i_cars_status ON cars(status, dtype);
""")
for _tbl, _col, _typ in (("cars", "extra", "TEXT"), ("cars", "encar_id", "INTEGER"), ("users", "src", "TEXT"), ("users", "seen", "INTEGER"),
                         ("users", "full_name", "TEXT"), ("users", "tg_user", "TEXT"), ("users", "reg", "INTEGER")):
    try:
        _db.execute("ALTER TABLE %s ADD COLUMN %s %s" % (_tbl, _col, _typ))
    except sqlite3.OperationalError:
        pass            # ustun allaqachon bor


def q(sql, args=(), one=False):
    with _dblock:
        rows = _db.execute(sql, args).fetchall()
    return (rows[0] if rows else None) if one else rows


def ex(sql, args=()):
    with _dblock:
        return _db.execute(sql, args).lastrowid


def kv_get(key, default=None):
    r = q("SELECT value FROM kv WHERE key=?", (key,), one=True)
    return r["value"] if r else default


def kv_incr(key):
    ex("INSERT INTO kv(key,value) VALUES(?,1) ON CONFLICT(key) DO UPDATE SET value=CAST(value AS INTEGER)+1", (key,))


def kv_set(key, value):
    ex("INSERT INTO kv(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))


def is_admin(uid):
    return uid in ADMIN_IDS


def is_seller(uid):
    return is_admin(uid) or q("SELECT 1 FROM sellers WHERE id=?", (uid,), one=True) is not None


def touch_user(u):
    """Foydalanuvchini bazaga yozadi / yangilaydi. (row, yangi_mi) qaytaradi."""
    uid = u["id"]
    name = (" ".join(x for x in (u.get("first_name"), u.get("last_name")) if x))[:64]
    uname = u.get("username") or ""
    row = q("SELECT * FROM users WHERE id=?", (uid,), one=True)
    if row is None:
        lang = "ru" if (u.get("language_code") or "").startswith("ru") else "uz"
        ex("INSERT OR IGNORE INTO users(id,name,username,lang,joined,seen) VALUES(?,?,?,?,?,?)", (uid, name, uname, lang, int(time.time()), int(time.time())))
        return q("SELECT * FROM users WHERE id=?", (uid,), one=True), True
    if row["name"] != name or row["username"] != uname or row["blocked"]:
        ex("UPDATE users SET name=?, username=?, blocked=0 WHERE id=?", (name, uname, uid))
    now = int(time.time())
    if not row["seen"] or now - row["seen"] > 300:
        ex("UPDATE users SET seen=? WHERE id=?", (now, uid))
    return row, False


def user_lang(uid):
    r = q("SELECT lang FROM users WHERE id=?", (uid,), one=True)
    return r["lang"] if r and r["lang"] in L else "uz"


def today_start():
    lt = time.localtime()
    return int(time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1)))


# ───────────────────────── TELEGRAM API ─────────────────────────
_local = threading.local()


def _conn():
    c = getattr(_local, "conn", None)
    if c is None:
        timeout = getattr(_local, "timeout", 20)
        c = (http.client.HTTPSConnection if API_TLS else http.client.HTTPConnection)(API_HOST, timeout=timeout)
        _local.conn = c
    return c


def _drop():
    c = getattr(_local, "conn", None)
    if c is not None:
        try: c.close()
        except Exception: pass
    _local.conn = None


def _request(method, body, ctype, tries):
    path = "/bot%s/%s" % (TOKEN, method)
    for i in range(tries):
        try:
            c = _conn()
            c.request("POST", path, body, {"Content-Type": ctype})
            data = json.loads(c.getresponse().read().decode("utf-8"))
        except Exception as e:      # tarmoq uzildi — ulanishni yangilab qayta urinamiz
            _drop()
            _local.err = (0, str(e))
            if i: time.sleep(1 + i)
            continue
        if data.get("ok"):
            return data["result"]
        code, desc = data.get("error_code", 0), data.get("description", "")
        _local.err = (code, desc)
        if code == 429:
            time.sleep(min(data.get("parameters", {}).get("retry_after", 2), 30) + 0.5)
            continue
        if code >= 500:
            time.sleep(1)
            continue
        if code != 403 and "not modified" not in desc:
            log.warning("API %s: %s %s", method, code, desc)
        return None
    return None


def api(method, _tries=3, **params):
    return _request(method, json.dumps(params).encode("utf-8"), "application/json", _tries)


def last_err():
    return getattr(_local, "err", (0, ""))


def send(chat, text, kb=None, **kw):
    p = {"chat_id": chat, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if kb is not None:
        p["reply_markup"] = kb
    p.update(kw)
    return api("sendMessage", **p)


def send_document(chat, path, caption=""):
    boundary = uuid.uuid4().hex
    with open(path, "rb") as f:
        content = f.read()
    parts = []
    for k, v in (("chat_id", str(chat)), ("caption", caption)):
        parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (boundary, k, v)).encode("utf-8"))
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"document\"; filename=\"%s\"\r\n"
                  "Content-Type: application/octet-stream\r\n\r\n" % (boundary, os.path.basename(path))).encode("utf-8"))
    parts.append(content)
    parts.append(("\r\n--%s--\r\n" % boundary).encode("utf-8"))
    return _request("sendDocument", b"".join(parts), "multipart/form-data; boundary=" + boundary, 2)


def ikb(rows):
    return {"inline_keyboard": rows}


def main_kb(uid, lang):
    T = L[lang]
    rows = [[T["b_cars"], T["b_search"]], [T["b_esearch"]], [T["b_fav"], T["b_sub"]], [T["b_orders"], T["b_calc"]], [T["b_mgr"]]]
    if is_seller(uid):
        rows += [[T["b_encar"], T["b_add"]], [T["b_mine"], T["b_leads"]], [T["b_stats"]]]
    if is_admin(uid):
        rows += [[T["b_bc"], T["b_sellers"]], [T["b_users"]]]
    rows += [[T["b_lang"]]]
    kb = [[{"text": x} for x in r] for r in rows]
    kb.insert(0, [{"text": T["b_app"], "web_app": {"url": MINI["url"]}} if MINI["url"] else {"text": T["b_app"]}])   # bosilganda to'g'ridan-to'g'ri ochiladi
    return {"keyboard": kb, "resize_keyboard": True}


def cancel_kb(lang, phone=False):
    rows = [[{"text": t(lang, "b_cancel")}]]
    if phone:
        rows.insert(0, [{"text": t(lang, "b_phone"), "request_contact": True}])
    return {"keyboard": rows, "resize_keyboard": True}


# ───────────────────────── KURS ─────────────────────────
_rates = {"KRW": float(getattr(config, "FALLBACK_RATE", 1350)), "_ts": 0}


def load_rates():
    raw = kv_get("rates")
    if raw:
        try: _rates.update(json.loads(raw))
        except Exception: pass


def refresh_rates():
    try:
        with urllib.request.urlopen(RATE_URL, timeout=15) as r:
            data = json.loads(r.read().decode("utf-8"))
        rates = data["rates"]
        new = {k: float(rates[k]) for k in ("KRW", "UZS", "RUB", "KZT") if k in rates}
        if new.get("KRW", 0) > 100:
            new["_ts"] = int(time.time())
            _rates.update(new)
            kv_set("rates", json.dumps(new))
            return True
    except Exception as e:
        log.info("Kurs yangilanmadi: %s", e)
    return False


def won(n):
    return "₩ {:,}".format(int(n))


def usd(n):
    return "${:,}".format(int(round(n / _rates["KRW"] / 10.0) * 10))


def price_str(n):
    return "%s (~%s)" % (won(n), usd(n))


def price_short(n):
    m = ("%.2f" % (n / 1e6)).rstrip("0").rstrip(".")
    return "₩%sM · %s" % (m, usd(n))


def parse_price(s):
    s = (s or "").lower()
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(mln|млн|million|m\b)", s)
    if m:
        v = int(float(m.group(1).replace(",", ".")) * 1e6)
    else:
        d = re.sub(r"\D", "", s)
        if not d or len(d) > 11:
            return None
        v = int(d)
        if v < 100000:          # 520 → 520만원
            v *= 10000
    return v if 100000 <= v <= 2_000_000_000 else None


# ───────────────────────── MASHINALAR ─────────────────────────
state = {}                      # uid -> {"k": ...}
last_q = {}                     # uid -> oxirgi qidiruv
slock = threading.Lock()


def get_car(cid):
    try:
        return q("SELECT * FROM cars WHERE id=? AND status!='deleted'", (int(cid),), one=True)
    except (TypeError, ValueError):
        return None


def can_manage(uid, car):
    return is_admin(uid) or (car["owner_id"] == uid and is_seller(uid))


def mgr_for(owner_id):
    r = q("SELECT username FROM users WHERE id=?", (owner_id,), one=True)
    if r and r["username"] and (is_seller(owner_id) and not is_admin(owner_id)):
        return r["username"]
    return MANAGER


def car_title(car):
    return "%s (%s)" % (car["title"], car["year"])


def cget(car, key):
    try:
        return car[key]
    except (KeyError, IndexError):
        return None


def car_extra_line(car, lang):
    raw = cget(car, "extra")
    if not raw:
        return ""
    try:
        e = json.loads(raw)
    except ValueError:
        return ""
    i = 0 if lang == "uz" else 1
    pick = lambda table, v: table[v][i] if v in table else esc(v)
    parts = []
    if e.get("fuel"):
        parts.append("⛽ " + pick(FUEL, e["fuel"]))
    if e.get("cc"):
        parts.append("🛢 %.1fL" % (e["cc"] / 1000.0))
    if e.get("trans"):
        parts.append("⚙️ " + pick(TRANS, e["trans"]))
    if e.get("color"):
        parts.append("🎨 " + pick(COLOR, e["color"]))
    return " · ".join(parts)


def car_caption(car, lang, manage=False):
    lines = []
    if car["status"] == "sold":
        lines.append(t(lang, "sold"))
    lines.append("<b>%s</b>" % esc(car_title(car)))
    lines.append("💰 <b>%s</b>" % (price_str(car["price"]) if car["price"] else "—"))
    lines.append("%s: %s" % (t(lang, "cond"), DT[car["dtype"]][lang] if car["dtype"] in DT else "❓"))
    extra = car_extra_line(car, lang)
    if extra:
        lines.append(extra)
    if car["km"]:
        lines.append("%s: %s km" % (t(lang, "km"), "{:,}".format(car["km"])))
    if car["note"]:
        lines.append("📝 " + esc(car["note"]))
    tail = "🆔 #%s" % car["id"]
    if manage:
        tail += "   %s: %s" % (t(lang, "views"), car["views"])
    lines.append(tail)
    return "\n".join(lines)


def car_kb(car, lang, uid):
    cid = car["id"]
    photos = json.loads(car["photos"] or "[]")
    faved = q("SELECT 1 FROM favs WHERE user_id=? AND car_id=?", (uid, cid), one=True)
    rows = []
    if car["status"] == "active":
        rows.append([{"text": t(lang, "k_lead"), "callback_data": "r:%s" % cid}])
    row = [{"text": t(lang, "k_faved" if faved else "k_fav"), "callback_data": "f:%s" % cid}]
    if len(photos) > 1:
        row.append({"text": t(lang, "k_photos", n=len(photos)), "callback_data": "p:%s" % cid})
    rows.append(row)
    rows.append([{"text": t(lang, "k_mgr"), "url": "https://t.me/%s" % mgr_for(car["owner_id"])}])
    if can_manage(uid, car):
        if cget(car, "encar_id"):
            rows.append([{"text": t(lang, "k_encar"), "url": "https://fem.encar.com/cars/detail/%s" % car["encar_id"]}])
        rows.append([
            {"text": t(lang, "k_sold" if car["status"] == "active" else "k_unsold"), "callback_data": "s:%s" % cid},
            {"text": t(lang, "k_price"), "callback_data": "e:%s" % cid},
            {"text": t(lang, "k_del"), "callback_data": "d:%s" % cid},
        ])
    return ikb(rows)


def send_card(chat, car, lang, uid, count_view=True):
    if count_view and car["owner_id"] != uid and not is_admin(uid):
        ex("UPDATE cars SET views=views+1 WHERE id=?", (car["id"],))
    cap = car_caption(car, lang, can_manage(uid, car))
    kb = car_kb(car, lang, uid)
    photos = json.loads(car["photos"] or "[]")
    if photos:
        r = api("sendPhoto", chat_id=chat, photo=photos[0], caption=cap, parse_mode="HTML", reply_markup=kb)
        if r is not None or last_err()[0] == 403:
            return r
    return send(chat, cap, kb)


def refresh_card(msg, car, lang, uid):
    """Karta xabarini (matn/rasm) yangilaydi."""
    cap = car_caption(car, lang, can_manage(uid, car))
    kb = car_kb(car, lang, uid)
    if msg.get("photo"):
        api("editMessageCaption", chat_id=msg["chat"]["id"], message_id=msg["message_id"], caption=cap, parse_mode="HTML", reply_markup=kb)
    else:
        api("editMessageText", chat_id=msg["chat"]["id"], message_id=msg["message_id"], text=cap, parse_mode="HTML", reply_markup=kb)


def car_rows(uid, key):
    if key == "all":
        return q("SELECT * FROM cars WHERE status='active' ORDER BY id DESC")
    if key in DT:
        return q("SELECT * FROM cars WHERE status='active' AND dtype=? ORDER BY id DESC", (key,))
    if key == "fav":
        return q("SELECT c.* FROM cars c JOIN favs f ON f.car_id=c.id WHERE f.user_id=? AND c.status!='deleted' ORDER BY c.id DESC", (uid,))
    if key == "mine":
        if is_admin(uid):
            return q("SELECT * FROM cars WHERE status!='deleted' ORDER BY id DESC")
        return q("SELECT * FROM cars WHERE owner_id=? AND status!='deleted' ORDER BY id DESC", (uid,))
    if key == "q":
        words = [w for w in re.split(r"\s+", last_q.get(uid, "").lower()) if w][:5]
        if not words:
            return None
        sql = "SELECT * FROM cars WHERE status='active'" + " AND search LIKE ?" * len(words) + " ORDER BY id DESC"
        return q(sql, tuple("%" + w.replace("%", "").replace("_", " ") + "%" for w in words))
    return []


def list_view(uid, lang, key, page=0):
    rows = car_rows(uid, key)
    if rows is None:
        return t(lang, "q_expired"), None
    kb = []
    if key == "all" or key in DT:
        filt = [("all", t(lang, "f_all"))] + [(k, v[lang].split(" / ")[0].split(" (")[0]) for k, v in DT.items()]
        frow = [{"text": ("✓ " if k == key else "") + name, "callback_data": "l:%s:0" % k} for k, name in filt]
        kb += [frow[:2], frow[2:]]
        title = t(lang, "t_all") + ((" — " + DT[key][lang]) if key in DT else "")
    elif key == "q":
        title = t(lang, "t_q", q=esc(last_q.get(uid, "")))
    else:
        title = t(lang, "t_" + key)
    n = len(rows)
    if n == 0:
        empty = {"q": t(lang, "empty_q", q=esc(last_q.get(uid, ""))), "fav": t(lang, "empty_fav")}.get(key, t(lang, "empty"))
        if key == "q":
            kb.append([{"text": t(lang, "es_srch"), "callback_data": "esq:"}])
        return "<b>%s</b>\n\n%s" % (title, empty), (ikb(kb) if kb else None)
    pages = (n + PAGE - 1) // PAGE
    page = max(0, min(int(page), pages - 1))
    for c in rows[page * PAGE:(page + 1) * PAGE]:
        label = "%s%s %s · %s" % ("🔴 " if c["status"] == "sold" else "", c["title"], c["year"], price_short(c["price"]))
        kb.append([{"text": label, "callback_data": "c:%s" % c["id"]}])
    if pages > 1:
        nav = []
        if page > 0:
            nav.append({"text": "◀️", "callback_data": "l:%s:%s" % (key, page - 1)})
        nav.append({"text": "%s / %s" % (page + 1, pages), "callback_data": "noop"})
        if page < pages - 1:
            nav.append({"text": "▶️", "callback_data": "l:%s:%s" % (key, page + 1)})
        kb.append(nav)
    return "<b>%s</b> — %s" % (title, t(lang, "count", n=n)), ikb(kb)


def parse_dtype(s):
    s = (s or "").lower().strip()
    for k, words in DT_WORDS.items():
        if any(s.startswith(w) or (len(w) > 1 and w in s) for w in words):
            return k
    return None


def parse_car(text):
    lines = [x.strip() for x in (text or "").strip().splitlines() if x.strip()]
    if len(lines) < 4:
        return None, "add_few"
    y = re.sub(r"\D", "", lines[1])
    if not y or not (1980 <= int(y[:4]) <= time.localtime().tm_year + 1):
        return None, "add_year"
    price = parse_price(lines[2])
    if price is None:
        return None, "add_price"
    dtype = parse_dtype(lines[3])
    if dtype is None:
        return None, "add_dtype"
    rest, km = lines[4:], None
    if rest and re.fullmatch(r"[\d\s.,]+\s*(km|км)?\.?", rest[0].lower()):
        d = re.sub(r"\D", "", rest[0])
        km = int(d) if d and len(d) < 8 else None
        rest = rest[1:]
    return {"title": lines[0][:60], "year": int(y[:4]), "price": price, "dtype": dtype, "km": km,
            "note": "\n".join(rest)[:500], "status": "active", "views": 0, "id": "—", "extra": ""}, None


def publish(uid, draft):
    d = draft["data"]
    photos = [fid for _, fid in sorted(draft["photos"])][:MAX_PHOTOS]
    search = ("%s %s" % (d["title"], d["year"])).lower()
    cid = ex("INSERT INTO cars(owner_id,title,year,price,dtype,km,note,photos,search,created,extra,encar_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
             (uid, d["title"], d["year"], d["price"], d["dtype"], d["km"], d["note"], json.dumps(photos), search, int(time.time()),
              d.get("extra") or "", draft.get("encar")))
    car = get_car(cid)
    targets = {r["user_id"] for r in q("SELECT user_id, keyword FROM subs") if r["keyword"] in search and r["user_id"] != uid}
    pool.submit(notify_new, car, list(targets))
    return car, len(photos), len(targets)


def notify_new(car, targets):
    try:
        if CHANNEL:
            cap = car_caption(car, "uz")
            kb = ikb([[{"text": "🚗 Batafsil / Подробнее", "url": "https://t.me/%s?start=car_%s" % (BOT.get("username", ""), car["id"])}]])
            photos = json.loads(car["photos"] or "[]")
            if photos:
                api("sendPhoto", chat_id=CHANNEL, photo=photos[0], caption=cap, parse_mode="HTML", reply_markup=kb)
            else:
                send(CHANNEL, cap, kb)
        for uid in targets:
            lang = user_lang(uid)
            if send(uid, t(lang, "sub_hit")) is not None:
                send_card(uid, car, lang, uid, count_view=False)
            time.sleep(0.05)
    except Exception:
        log.exception("notify_new")


# ───────────────────────── XABARLAR ─────────────────────────
def show_menu(chat, uid, lang, text=None):
    send(chat, text or t(lang, "menu"), main_kb(uid, lang))


def show_list(chat, uid, lang, key):
    text, kb = list_view(uid, lang, key)
    send(chat, text, kb)


def show_subs(chat, uid, lang, prefix=""):
    subs = q("SELECT keyword FROM subs WHERE user_id=? ORDER BY keyword", (uid,))
    text = prefix + t(lang, "sub_head") + (t(lang, "sub_list") if subs else "")
    kb = ikb([[{"text": "❌ " + s["keyword"], "callback_data": "us:" + s["keyword"]}] for s in subs]) if subs else None
    send(chat, text, kb)


def calc_text(lang, v):
    lines = ["🧮 <b>%s</b>" % won(v), "≈ <b>%s</b>" % "${:,}".format(int(round(v / _rates["KRW"])))]
    d = v / _rates["KRW"]
    for cur, sign in (("UZS", "so'm" if lang == "uz" else "сум"), ("RUB", "₽"), ("KZT", "₸")):
        if _rates.get(cur):
            lines.append("≈ {:,} {}".format(int(round(d * _rates[cur], -3)), sign))
    when = time.strftime("%d.%m %H:%M", time.localtime(_rates["_ts"])) if _rates.get("_ts") else "~"
    lines.append("\n" + t(lang, "rate", r=int(round(_rates["KRW"])), when=when))
    return "\n".join(lines)


def stats_text(uid, lang):
    ts = today_start()
    own = "" if is_admin(uid) else " AND owner_id=%d" % uid
    lead_own = "" if is_admin(uid) else " AND car_id IN (SELECT id FROM cars WHERE owner_id=%d)" % uid
    g = lambda sql, a=(): q(sql, a, one=True)[0] or 0
    text = t(lang, "stats",
             users=g("SELECT COUNT(*) FROM users"), users_t=g("SELECT COUNT(*) FROM users WHERE joined>=?", (ts,)),
             active=g("SELECT COUNT(*) FROM cars WHERE status='active'" + own),
             sold=g("SELECT COUNT(*) FROM cars WHERE status='sold'" + own),
             leads=g("SELECT COUNT(*) FROM leads WHERE 1=1" + lead_own),
             leads_t=g("SELECT COUNT(*) FROM leads WHERE created>=?" + lead_own, (ts,)),
             views=g("SELECT SUM(views) FROM cars WHERE status!='deleted'" + own))
    top = q("SELECT * FROM cars WHERE status='active' AND views>0" + own + " ORDER BY views DESC LIMIT 5")
    if top:
        text += t(lang, "stats_top") + "".join("\n#%s %s — 👁 %s" % (c["id"], esc(car_title(c)), c["views"]) for c in top)
    return text


def leads_text(uid, lang):
    own = "" if is_admin(uid) else " AND c.owner_id=%d" % uid
    rows = q("SELECT l.*, c.title, c.year, u.name, u.username FROM leads l JOIN cars c ON c.id=l.car_id "
             "LEFT JOIN users u ON u.id=l.user_id WHERE 1=1" + own + " ORDER BY l.id DESC LIMIT 15")
    erows = q("SELECT l.*, u.name, u.username FROM eleads l LEFT JOIN users u ON u.id=l.user_id ORDER BY l.id DESC LIMIT 10") if is_admin(uid) else []
    if not rows and not erows:
        return t(lang, "leads_empty")
    out = [t(lang, "leads_head")] if rows else []
    for r in rows:
        who = esc(r["name"] or "?") + ((" @" + r["username"]) if r["username"] else "")
        out.append("\n%s · #%s %s (%s)\n👤 %s · 📞 %s" % (time.strftime("%d.%m %H:%M", time.localtime(r["created"])),
                                                       r["car_id"], esc(r["title"]), r["year"], who, esc(r["phone"] or "—")))
    if erows:
        out.append(t(lang, "leads_enc_head"))
        for r in erows:
            who = esc(r["name"] or "?") + ((" @" + r["username"]) if r["username"] else "")
            out.append("\n%s · %s\n👤 %s · 📞 %s" % (time.strftime("%d.%m %H:%M", time.localtime(r["created"])), esc(r["title"] or "Encar #%s" % r["enc_id"]),
                                                  who, esc(r["phone"] or "—")))
    return "\n".join(out)


def make_lead(chat, uid, lang, car, phone):
    if q("SELECT 1 FROM leads WHERE user_id=? AND car_id=? AND created>?", (uid, car["id"], int(time.time()) - 86400), one=True):
        return show_menu(chat, uid, lang, t(lang, "lead_dup"))
    lead_id = ex("INSERT INTO leads(car_id,user_id,phone,created) VALUES(?,?,?,?)", (car["id"], uid, phone, int(time.time())))
    show_menu(chat, uid, lang, t(lang, "lead_ok"))
    u = q("SELECT * FROM users WHERE id=?", (uid,), one=True)
    name = '<a href="tg://user?id=%d">%s</a>' % (uid, esc(u["name"] or "Mijoz")) + ((" (@%s)" % u["username"]) if u["username"] else "")
    for rid in {car["owner_id"]} | ADMIN_IDS:
        rl = user_lang(rid)
        kb = ikb([[{"text": t(rl, "k_write"), "url": "https://t.me/" + u["username"]}]]) if u["username"] else ikb([])
        if rid in ADMIN_IDS:
            kb["inline_keyboard"].append([{"text": "📦 Buyurtma ochish", "callback_data": "on:l:%d" % lead_id}])
        kb = kb if kb["inline_keyboard"] else None
        send(rid, t(rl, "lead_new", id=car["id"], car=esc(car_title(car)), price=price_str(car["price"]), name=name, phone=esc(phone)), kb)


def user_link(uid, u):
    nm = esc(((u["full_name"] if u and "full_name" in u.keys() and u["full_name"] else (u["name"] if u else "")) or "Mijoz"))
    return '<a href="tg://user?id=%d">%s</a>' % (uid, nm) + ((" (@%s)" % u["username"]) if u and u["username"] else "")


def write_kb(rl, uid, u):
    url = ("https://t.me/" + u["username"]) if u and u["username"] else "tg://user?id=%d" % uid
    return ikb([[{"text": t(rl, "k_write"), "url": url}]])


def _with_order_btn(kb, typ, lid):
    kb["inline_keyboard"].append([{"text": "📦 Buyurtma ochish", "callback_data": "on:%s:%d" % (typ, lid)}])
    return kb


def enc_lead_core(uid, eid, u=None):
    """So'rovni bazaga yozadi va adminlarga DARHOL xabar yuboradi. (lead_id, mashina nomi) qaytaradi."""
    dup = q("SELECT * FROM eleads WHERE user_id=? AND enc_id=? AND created>?", (uid, eid, int(time.time()) - 6 * 3600), one=True)
    res, err = fetch_encar(eid)
    car = ("%s %s" % (res["draft"]["title"], res["draft"]["year"])) if res else "Encar #%d" % eid
    price = res["enc_price"] * (1 + ES_MARKUP / 100.0) if res and res["enc_price"] else None
    u = q("SELECT * FROM users WHERE id=?", (uid,), one=True) or u
    if dup:
        lid = dup["id"]
    else:
        ph = u["phone"] if u and "phone" in u.keys() else None
        lid = ex("INSERT INTO eleads(enc_id,title,price,user_id,phone,created) VALUES(?,?,?,?,?,?)",
                 (eid, car, int(price) if price else None, uid, ph, int(time.time())))
        for rid in ADMIN_IDS:
            rl = user_lang(rid)
            send(rid, t(rl, "el_new", car=esc(car), price=price_str(price) if price else "—", link="https://fem.encar.com/cars/detail/%d" % eid,
                        name=user_link(uid, u), phone=esc(ph or "—")), _with_order_btn(write_kb(rl, uid, u), "e", lid))
    return lid, car


def enc_lead(chat, uid, lang, eid):
    """Mini App / havola orqali Encar mashinasiga so'rov: adminlarga DARHOL xabar boradi."""
    lid, car = enc_lead_core(uid, eid)
    state[uid] = {"k": "elead", "id": lid, "car": car}
    send(chat, t(lang, "el_ok", car=esc(car)), cancel_kb(lang, phone=True))
    send(chat, "👇", ikb([[{"text": t(lang, "k_mgr"), "url": "https://t.me/" + MANAGER}]]))


def verify_init(init):
    """Telegram Mini App initData tekshiruvi (HMAC). To'g'ri bo'lsa foydalanuvchi dict'i, aks holda None."""
    import hmac, hashlib
    try:
        d = dict(urllib.parse.parse_qsl(init or "", keep_blank_values=True))
        h = d.pop("hash", "")
        chk = "\n".join("%s=%s" % (k, d[k]) for k in sorted(d))
        sec = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
        if not h or not hmac.compare_digest(hmac.new(sec, chk.encode(), hashlib.sha256).hexdigest(), h):
            return None
        if time.time() - int(d.get("auth_date", "0")) > 86400 * 2:
            return None
        return json.loads(d.get("user", "{}"))
    except Exception:
        return None


def web_lead(body):
    u = verify_init(body.get("init"))
    eid = body.get("id")
    if not u or not u.get("id"):
        return {"ok": False, "error": "auth"}
    if not (isinstance(eid, (int, str)) and str(eid).isdigit() and 6 <= len(str(eid)) <= 10):
        return {"ok": False, "error": "id"}
    uid = int(u["id"])
    key = "lead:%d" % uid
    now = time.time()
    if now - _lead_t.get(key, 0) < 3:
        return {"ok": True}
    _lead_t[key] = now
    lang = user_lang(uid)
    lid, car = enc_lead_core(uid, int(eid), {"id": uid, "name": (u.get("first_name") or "Mijoz"), "username": u.get("username") or "", "phone": None})
    state[uid] = {"k": "elead", "id": lid, "car": car}
    send(uid, t(lang, "el_ok", car=esc(car)), cancel_kb(lang, phone=True))
    return {"ok": True}


_lead_t = {}


def start_arg(chat, uid, lang, arg):
    if arg.startswith("car_"):
        car = get_car(arg[4:])
        send_card(chat, car, lang, uid) if car else send(chat, t(lang, "no_car"))
    elif arg.startswith("enc_") and arg[4:].isdigit():
        enc_lead(chat, uid, lang, int(arg[4:]))


def users_text(lang):
    now = int(time.time()); ts = today_start()
    g = lambda sql, a=(): q(sql, a, one=True)[0] or 0
    day = time.strftime("%Y%m%d")
    text = t(lang, "u_rep", total=g("SELECT COUNT(*) FROM users"), active=g("SELECT COUNT(*) FROM users WHERE blocked=0"),
             blocked=g("SELECT COUNT(*) FROM users WHERE blocked=1"), t1=g("SELECT COUNT(*) FROM users WHERE joined>=?", (ts,)),
             t7=g("SELECT COUNT(*) FROM users WHERE joined>=?", (now - 7 * 86400,)), t30=g("SELECT COUNT(*) FROM users WHERE joined>=?", (now - 30 * 86400,)),
             a7=g("SELECT COUNT(*) FROM users WHERE seen>=?", (now - 7 * 86400,)), ph=g("SELECT COUNT(*) FROM users WHERE phone IS NOT NULL AND phone!=''"),
             uz=g("SELECT COUNT(*) FROM users WHERE lang='uz'"), ru=g("SELECT COUNT(*) FROM users WHERE lang='ru'"),
             v1=kv_get("v:" + day, 0), vall=kv_get("v:all", 0),
             l1=g("SELECT COUNT(*) FROM leads WHERE created>=?", (ts,)) + g("SELECT COUNT(*) FROM eleads WHERE created>=?", (ts,)),
             lall=g("SELECT COUNT(*) FROM leads") + g("SELECT COUNT(*) FROM eleads"))
    text += t(lang, "u_reg", n=g("SELECT COUNT(*) FROM users WHERE reg IS NOT NULL"))
    src = q("SELECT src, COUNT(*) c FROM users WHERE src IS NOT NULL AND src!='' GROUP BY src ORDER BY c DESC LIMIT 6")
    if src:
        text += t(lang, "u_src") + "".join("\n• %s — %s" % (esc(r["src"]), r["c"]) for r in src)
    rec = q("SELECT * FROM users ORDER BY joined DESC LIMIT 10")
    if rec:
        text += t(lang, "u_recent") + "".join("\n%s · %s%s" % (time.strftime("%d.%m %H:%M", time.localtime(r["joined"] or 0)), esc(r["name"] or "?"),
                                                              (" @" + r["username"]) if r["username"] else "") for r in rec)
    return text


def export_users():
    path = os.path.join(BASE, "users_export.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "full_name", "username", "tg_username_entered", "phone", "lang", "registered", "joined", "last_seen", "blocked", "source"])
        fmt = lambda ts: time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else ""
        for r in q("SELECT * FROM users ORDER BY joined"):
            w.writerow([r["id"], r["name"], r["full_name"] or "", ("@" + r["username"]) if r["username"] else "",
                        ("@" + r["tg_user"]) if r["tg_user"] else "", r["phone"] or "", r["lang"], fmt(r["reg"]), fmt(r["joined"]),
                        fmt(r["seen"]), r["blocked"], r["src"] or ""])
    return path


# ───────────────────────── ENCAR ─────────────────────────
_img_base = [None]


def encar_id_from_text(text, loose=False):
    s = (text or "").strip()
    if "encar" in s.lower():
        m = re.search(r"(?<!\d)(\d{7,9})(?!\d)", s)
        return int(m.group(1)) if m else None
    if loose and re.fullmatch(r"\d{7,9}", s):
        return int(s)
    return None


_DIRECT = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_use_direct = [False]


def _get_once(url, headers, timeout, direct):
    req = urllib.request.Request(url, headers=headers)
    try:
        r = (_DIRECT.open(req, timeout=timeout) if direct else urllib.request.urlopen(req, timeout=timeout))
        with r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        try:
            body = e.read()[:300]
        except Exception:
            body = b""
        return e.code, (e.headers.get("Content-Type", "") if e.headers else ""), body
    except Exception as e:
        return 0, "", str(e).encode("utf-8", "replace")[:300]


_use_curl = [False]


def _curl_get(url, headers, timeout):
    """Termux'dagi curl orqali (Encar python so'rovini 407 bilan to'sadi, curl'ni esa o'tkazadi)."""
    cmd = ["curl", "-sS", "--compressed", "-m", str(timeout), "-w", "\n%{http_code}"]
    for k, v in headers.items():
        cmd += ["-H", "%s: %s" % (k, v)]
    cmd.append(url)
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout + 5)
    except Exception as e:
        return 0, "", str(e).encode("utf-8", "replace")[:300]
    out = r.stdout
    i = out.rfind(b"\n")
    code = out[i + 1:].strip() if i >= 0 else b""
    body = out[:i] if i >= 0 else out
    try:
        st = int(code)
    except ValueError:
        st = 0
    if st == 0:
        return 0, "", (r.stderr or b"curl xato")[:300]
    return st, "", body


def http_get(url, headers, timeout=20):
    """(status, content_type, body). Tarmoq xatosida status=0.
    407/403 (sayt python so'rovini to'sganda) — curl orqali qayta urinadi."""
    if _use_curl[0]:
        return _curl_get(url, headers, timeout)
    res = _get_once(url, headers, timeout, False)
    if res[0] in (407, 403) and shutil.which("curl"):
        r2 = _curl_get(url, headers, timeout)
        if r2[0] == 200:
            _use_curl[0] = True
            log.info("curl orqali ulanish yoqildi (python so'rovi %s)", res[0])
            return r2
    return res


def code_of(text, table):
    s = str(text or "")
    for code, words in table:
        if any(w in s for w in words):
            return code
    return s.strip() or None


FUEL_MAP = [("phev", ("플러그인",)), ("hybrid", ("하이브리드", "+전기", "가솔린+", "디젤+")), ("lpg", ("LPG", "LPI", "엘피지")),
            ("gasoline", ("가솔린",)), ("diesel", ("디젤",)), ("electric", ("전기",)), ("hydrogen", ("수소",))]
TRANS_MAP = [("dct", ("세미오토", "DCT")), ("cvt", ("CVT", "무단")), ("auto", ("오토", "자동")), ("manual", ("수동",))]
COLOR_MAP = [("pearl", ("진주",)), ("white", ("흰", "백")), ("black", ("검정", "검은", "흑")), ("silver", ("은색", "은회", "명은")),
             ("gray", ("쥐", "회")), ("blue", ("청", "파랑", "파란", "하늘")), ("red", ("빨강", "빨간", "적")), ("brown", ("갈색",)),
             ("green", ("녹", "연두")), ("beige", ("베이지",)), ("gold", ("금색",)), ("orange", ("주황",)), ("yellow", ("노랑", "노란")),
             ("purple", ("보라",)), ("pink", ("분홍",))]


def fetch_encar(eid, maxp=None):
    """Encar e'lonidan ma'lumot oladi. (natija, None) yoki (None, xato_matni)."""
    st, ct, body = http_get("%s/v1/readside/vehicle/%d" % (ENCAR_API, eid), ENC_HEADERS)
    if st == 0:
        return None, "internet: " + body.decode("utf-8", "replace")[:60]
    if st != 200:
        return None, "HTTP %s" % st
    try:
        j = json.loads(body.decode("utf-8"))
    except ValueError:
        return None, "JSON"
    if "category" not in j and isinstance(j.get("data"), dict):
        j = j["data"]
    cat, spec, adv = j.get("category") or {}, j.get("spec") or {}, j.get("advertisement") or {}
    title = (ko_tr(cat.get("manufacturerName")) + " " + ko_tr(cat.get("modelName") or cat.get("modelGroupName"))).strip()[:60]
    ym = str(cat.get("yearMonth") or "")
    try:
        year = int(str(cat.get("formYear") or ym[:4])[:4])
    except ValueError:
        year = 0
    if not title or not year:
        return None, "ma'lumot formati (/encartest ni ishlating)"

    def num(v):
        try:
            return int(float(v))
        except (TypeError, ValueError):
            return None

    price_man = num(adv.get("price"))
    enc_price = price_man * 10000 if price_man else None
    extra = {"fuel": code_of(spec.get("fuelName"), FUEL_MAP), "trans": code_of(spec.get("transmissionName"), TRANS_MAP),
             "color": code_of(spec.get("colorName"), COLOR_MAP), "cc": num(spec.get("displacement"))}
    km = num(spec.get("mileage"))
    paths, seen = [], set()
    for p in j.get("photos") or []:
        path = (p.get("path") or p.get("url") or "") if isinstance(p, dict) else ""
        if path and path not in seen:
            seen.add(path)
            paths.append(path)
    cn_ = j.get("condition") or {}
    sz_ = cn_.get("seizing") or {}
    _cond_cache[eid] = {"seizing": sz_.get("seizingCount"), "pledge": sz_.get("pledgeCount")} if sz_ else None
    ct_, pt_ = j.get("contact") or {}, j.get("partnership") or {}
    dl_ = pt_.get("dealer") or {}
    fm_ = dl_.get("firm") or {}
    ph_ = re.sub(r"[^0-9+\-() ]", "", str(ct_.get("no") or ct_.get("phone") or ct_.get("tel") or dl_.get("phone") or ""))[:20]
    dealer = {"name": str(dl_.get("name") or fm_.get("name") or ct_.get("userName") or "")[:40],
              "phone": ph_.strip(), "address": str(ct_.get("address") or fm_.get("address") or "")[:90]}
    draft = {"title": title, "year": year, "price": enc_price, "dtype": None, "km": km if km else None, "note": "",
             "status": "active", "views": 0, "id": "—", "extra": json.dumps({k: v for k, v in extra.items() if v}, ensure_ascii=False)}
    return {"draft": draft, "paths": paths[:(maxp or MAX_PHOTOS)], "enc_price": enc_price, "dealer": dealer}, None


def fetch_image(path):
    if path.startswith("http"):
        cands, base_len = [path], 0
    else:
        path = path if path.startswith("/") else "/" + path
        order = ([_img_base[0]] if _img_base[0] else []) + [b for b in IMG_BASES if b != _img_base[0]]
        cands, base_len = [b + path for b in order], len(path)
    for url in cands:
        st, ct, body = http_get(url, IMG_HEADERS)
        if st == 200 and ct.lower().startswith("image/") and len(body) > 500:
            if base_len:
                _img_base[0] = url[:-base_len]      # ishlagan manzilni eslab qolamiz
            return body
    return None


def build_multipart(fields, files):
    b = uuid.uuid4().hex
    parts = [('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, k, v)).encode("utf-8") for k, v in fields.items()]
    for name, fname, data, ctype in files:
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                      % (b, name, fname, ctype)).encode("utf-8"))
        parts += [data, b"\r\n"]
    parts.append(("--%s--\r\n" % b).encode("utf-8"))
    return b"".join(parts), "multipart/form-data; boundary=" + b


def upload_photos(chat, imgs):
    """Rasmlarni Telegramga yuklaydi (album sifatida) va file_id larini qaytaradi."""
    if not imgs:
        return []
    try:
        if len(imgs) == 1:
            body, ctype = build_multipart({"chat_id": chat, "disable_notification": "true"}, [("photo", "1.jpg", imgs[0], "image/jpeg")])
            r = _request("sendPhoto", body, ctype, 2)
            return [r["photo"][-1]["file_id"]] if r else []
        media = [{"type": "photo", "media": "attach://p%d" % i} for i in range(len(imgs))]
        body, ctype = build_multipart({"chat_id": chat, "media": json.dumps(media), "disable_notification": "true"},
                                      [("p%d" % i, "%d.jpg" % i, d, "image/jpeg") for i, d in enumerate(imgs)])
        r = _request("sendMediaGroup", body, ctype, 2)
        return [m["photo"][-1]["file_id"] for m in r] if r else []
    except Exception:
        log.exception("upload_photos")
        return []


def preview_text(st, lang):
    d, n = st["data"], len(st["photos"])
    if st.get("encar"):
        return t(lang, "e_preview", card=car_caption(d, lang), n=n, enc=won(st["enc_price"]) if st.get("enc_price") else "—")
    return t(lang, "add_preview", card=car_caption(d, lang), n=n)


def preview_kb(lang, dtype):
    i = 0 if lang == "uz" else 1
    row = [{"text": ("✓ " if dtype == k else "") + DT_SHORT[k][i], "callback_data": "et:" + k} for k in ("butun", "yengil", "pachoq")]
    return ikb([row, [{"text": t(lang, "k_pub"), "callback_data": "pub"}, {"text": t(lang, "b_cancel"), "callback_data": "x"}]])


def do_encar_import(chat, uid, lang, eid):
    dup = q("SELECT id FROM cars WHERE encar_id=? AND status!='deleted'", (eid,), one=True)
    if dup:
        send(chat, t(lang, "e_dup", id=dup["id"]))
        car = get_car(dup["id"])
        return send_card(chat, car, lang, uid, count_view=False) if car else None
    send(chat, t(lang, "e_wait"), cancel_kb(lang))
    res, err = fetch_encar(eid)
    if err:
        log.info("Encar %s: %s", eid, err)
        return send(chat, t(lang, "e_fail", err=esc(err)))
    with ThreadPoolExecutor(max_workers=4) as tp:
        imgs = [b for b in tp.map(fetch_image, res["paths"]) if b]
    fids = upload_photos(chat, imgs)
    st = {"k": "add", "photos": list(enumerate(fids)), "data": res["draft"], "encar": eid, "enc_price": res["enc_price"]}
    state[uid] = st
    send(chat, preview_text(st, lang), preview_kb(lang, None))
    if not fids:
        send(chat, t(lang, "e_no_photo"))


def apply_override(chat, lang, st, body):
    d, b = st["data"], body.strip()
    m = re.match(r"(?is)^(izoh|note|описание|комментарий|заметка)\s*[:：]\s*(.*)$", b)
    if m:
        d["note"] = m.group(2).strip()[:500]
    else:
        plain = re.sub(r"(만원|만|₩|won)", "", b, flags=re.I)
        if not re.search(r"[^\W\d_]", plain):
            v = parse_price(plain)
            if v is None:
                return send(chat, t(lang, "calc_bad"))
            d["price"] = v
        else:
            d["title"] = b[:60]
    send(chat, preview_text(st, lang), preview_kb(lang, d["dtype"]))


def encar_diag(eid):
    url = "%s/v1/readside/vehicle/%d" % (ENCAR_API, eid)
    st, ct, body = http_get(url, ENC_HEADERS)
    out = ["GET %s\nHTTP %s  %s" % (url, st, ct)]
    if st == 200:
        try:
            j = json.loads(body.decode("utf-8"))
            out.append("keys: " + ", ".join(list(j)[:40]))
            for k in ("category", "spec", "advertisement"):
                if isinstance(j.get(k), dict):
                    out.append("%s: %s" % (k, json.dumps(j[k], ensure_ascii=False)[:380]))
            ph = j.get("photos") or []
            out.append("photos: %d  first: %s" % (len(ph), json.dumps(ph[0], ensure_ascii=False)[:200] if ph else "-"))
            path = (ph[0].get("path") if ph and isinstance(ph[0], dict) else "") or ""
            for base in IMG_BASES if path else []:
                s2, c2, b2 = http_get(base + path, IMG_HEADERS)
                out.append("img %s → HTTP %s %s %dB" % (base, s2, c2, len(b2)))
            res, err = fetch_encar(eid)
            out.append("parse: " + (err or json.dumps(res["draft"], ensure_ascii=False)[:400]))
        except Exception as e:
            out.append("xato: %s" % e)
    else:
        out.append(body.decode("utf-8", "replace")[:250])
    return "\n".join(out)[:3500]


# ───────────────────────── ENCAR QIDIRUV (mijoz model yozadi) ─────────────────────────
_ko_keys = list(KO)
ES_BRANDS = set(_ko_keys[:_ko_keys.index("쏘나타")])
ES_REV = {}
for _k, _v in KO.items():
    if _v and _v.lower().replace(" ", "") not in ES_REV:
        ES_REV[_v.lower().replace(" ", "")] = _k
ES_REV.update({"mercedes": "벤츠", "benz": "벤츠", "mercedesbenz": "벤츠", "vw": "폭스바겐", "ssangyong": "쌍용", "kgm": "KG모빌리티",
               "renault": "르노코리아", "chevy": "쉐보레", "elantra": "아반떼", "santafe": "싼타페", "bmw": "BMW", "land rover": "랜드로버",
               "landrover": "랜드로버", "mini": "미니", "tesla": "테슬라", "sorento": "쏘렌토", "carnival": "카니발", "tucson": "투싼",
               "sportage": "스포티지", "palisade": "팰리세이드", "grandeur": "그랜저", "sonata": "쏘나타", "avante": "아반떼", "kona": "코나",
               "casper": "캐스퍼", "staria": "스타리아", "starex": "스타렉스", "porter": "포터", "bongo": "봉고", "morning": "모닝", "ray": "레이",
               "seltos": "셀토스", "mohave": "모하비", "niro": "니로", "stinger": "스팅어", "torres": "토레스", "rexton": "렉스턴", "korando": "코란도"})
ES_BRANDS.update({"벤츠", "르노코리아", "BMW"})
_es_cache = {}
esq = {}


def es_parse(text):
    """'sonata 2020', 'Kia K5 2019-2022' → (brand, model, y1, y2, rest). Hammasi koreyscha Encar nomlari."""
    s0 = text.lower()
    years = [int(x) for x in re.findall(r"(?<!\d)(19[89]\d|20[0-3]\d)(?!\d)", s0)]
    s0 = re.sub(r"(?<!\d)(19[89]\d|20[0-3]\d)(?!\d)", " ", s0)
    words = [w for w in re.split(r"[\s,;/+\-~]+", s0) if w]
    brand = model = None
    rest = []
    i = 0
    while i < len(words):
        hit = None
        for n in (2, 1):
            key = "".join(words[i:i + n])
            if len(words[i:i + n]) == n and (key in ES_REV or key in KO):
                hit = (ES_REV.get(key) or key, n)
                break
        if hit:
            val, n = hit
            if val in ES_BRANDS and not brand:
                brand = val
            elif not model:
                model = val
            i += n
            continue
        w = words[i]
        if re.search(r"\d", w) and re.fullmatch(r"[a-z0-9]{2,6}", w) and not model:
            model = w.upper()
        elif re.search(r"[가-힣]", w):
            if w in ES_BRANDS and not brand:
                brand = w
            elif not model:
                model = w
        else:
            rest.append(w)
        i += 1
    y1, y2 = (min(years), max(years)) if years else (None, None)
    return brand, model, y1, y2, rest


def es_q(brand, model, y1, y2, keyword=None, fuel=None, pmax=None):
    leaves = ["Hidden.N.", "SellType.일반.", "ServiceCopyCar.ORIGINAL."]
    if brand:
        leaves.append("Manufacturer.%s." % brand)
    if model:
        leaves.append("ModelGroup.%s." % model)
    if fuel:
        leaves.append("FuelType.%s." % fuel)
    if keyword:
        leaves.append("Keyword.%s." % keyword)
    if y1:
        leaves.append("Year.range(%d01..%d12)." % (y1, y2))
    if pmax:
        leaves.append("Price.range(..%d)." % pmax)        # Encar narxi 만원 hisobida
    return "(And." + "_.".join(leaves) + ")"


ES_SAFE = re.compile(r"[^0-9A-Za-z가-힣 ()\-]")
ES_FUELS = {"전기"}
ES_SORTS = {"ModifiedDate", "PriceAsc", "MileageAsc", "Year"}


def es_clean(v):
    return ES_SAFE.sub("", v or "").strip()[:30]


def es_attempts2(mf="", mg="", text="", fuel=None, pmax=None):
    """Brend/model/yoqilg'i/narx filtrlari + erkin matn → Encar so'rovlari ro'yxati (birinchisi eng aniq)."""
    y1 = y2 = None
    brand, model = mf or None, mg or None
    kw = ""
    text = (text or "").strip()
    if text:
        b, m, y1, y2, rest = es_parse(text)
        brand, model = brand or b, model or m
        kw = re.sub(r"\s+", " ", re.sub(r"(?<!\d)(19[89]\d|20[0-3]\d)(?!\d)", " ", text)).strip()[:30]
    F = {"fuel": fuel, "pmax": pmax}
    out = []
    if brand or model or not text:
        out.append(es_q(brand, model, y1, y2, **F))
    if kw:
        out.append(es_q(mf or None, None, y1, y2, keyword=kw, **F))
    elif mg:
        out.append(es_q(mf or None, None, None, None, keyword=mg, **F))
    res = []
    for a in out:
        if a not in res:
            res.append(a)
    return res


def es_attempts(text):
    return es_attempts2("", "", text)


def es_url(qs, offset, limit, kind="premium", sort="ModifiedDate"):
    return "%s/search/car/list/%s?count=true&q=%s&sr=%s" % (ENCAR_API, kind, urllib.parse.quote(qs, safe="()._"),
                                                            urllib.parse.quote("|%s|%d|%d" % (sort, offset, limit), safe=""))


def es_fetch(qs, offset, limit, sort="ModifiedDate"):
    """(count, items, xato)"""
    key = (qs, offset, limit, sort)
    c = _es_cache.get(key)
    if c and time.time() - c[0] < 600:
        return c[1], c[2], None
    variants = [qs]
    lite = qs.replace("SellType.일반._.ServiceCopyCar.ORIGINAL._.", "")      # ba'zan qat'iy filtrlar rad etiladi
    if lite != qs:
        variants.append(lite)
    tried = []
    st, body = 0, b""
    for q_ in variants:
        for kind in ("premium", "general"):
            st, ct, body = http_get(es_url(q_, offset, limit, kind, sort), ENC_HEADERS)
            tried.append("%s:%s" % (kind[:3], st))
            if st == 200 and body.strip():
                break
        if st == 200 and body.strip():
            break
    if st == 0:
        return 0, [], "internet: " + body.decode("utf-8", "replace")[:60]
    if st != 200 or not body.strip():
        return 0, [], "HTTP %s (%s)" % (st, ", ".join(tried))
    try:
        j = json.loads(body.decode("utf-8"))
    except ValueError:
        return 0, [], "JSON"
    items = j.get("SearchResults") or []
    cnt = int(j.get("Count") or 0)
    if len(_es_cache) > 200:
        _es_cache.clear()
    _es_cache[key] = (time.time(), cnt, items)
    return cnt, items, None


def es_item(it):
    """Encar qidiruv natijasi → ichki ko'rinish."""
    def num(v):
        try:
            return int(float(v))
        except (TypeError, ValueError):
            return None
    eid = num(it.get("Id"))
    title = (ko_tr(it.get("Manufacturer")) + " " + ko_tr(it.get("Model"))).strip()
    badge = ko_tr(it.get("Badge") or "")
    ym = num(it.get("Year")) or 0
    year = ym // 100 if ym > 10000 else ym
    price = num(it.get("Price"))
    photo = ""
    ph = it.get("Photos")
    if isinstance(ph, list) and ph and isinstance(ph[0], dict):
        photo = ph[0].get("location") or ph[0].get("path") or ""
    if not photo:
        photo = it.get("Photo") or ""
        if photo and not re.search(r"\.(jpe?g|png|webp)$", photo, re.I):
            photo += "001.jpg"
    return {"id": eid, "title": title, "badge": badge, "year": year, "km": num(it.get("Mileage")),
            "price": price * 10000 if price else None, "fuel": code_of(it.get("FuelType"), FUEL_MAP) if it.get("FuelType") else None,
            "photo": photo}


def es_caption(x, lang):
    i = 0 if lang == "uz" else 1
    lines = ["🚗 <b>%s</b> %s" % (esc(x["title"]), x["year"] or "")]
    if x["badge"]:
        lines.append(esc(x["badge"][:60]))
    km = "{:,} km".format(x["km"]) if x["km"] else t(lang, "es_nokm")
    fuel = FUEL[x["fuel"]][i] if x["fuel"] in FUEL else ""
    lines.append("📍 %s%s" % (km, (" · ⛽ " + fuel) if fuel else ""))
    if x["price"]:
        p = x["price"] * (1 + ES_MARKUP / 100.0)
        lines.append("💵 <b>%s</b>" % price_str(p))
    return "\n".join(lines)[:1000]


def send_photo_bytes(chat, data, caption, kb):
    try:
        body, ctype = build_multipart({"chat_id": chat, "caption": caption, "parse_mode": "HTML", "reply_markup": json.dumps(kb)},
                                      [("photo", "1.jpg", data, "image/jpeg")])
        return _request("sendPhoto", body, ctype, 2)
    except Exception:
        log.exception("send_photo_bytes")
        return None


def do_esearch(chat, uid, lang, text, page=0, attempt=None):
    PER = 5
    text = re.sub(r"\s+", " ", text).strip()[:60]
    if not text:
        return
    if page == 0:
        send(chat, t(lang, "es_wait"))
    offset = page * PER
    atts = [attempt] if attempt else es_attempts(text)
    cnt, items, err = 0, [], None
    used = None
    err = None
    for a in atts:
        c2, it2, e2 = es_fetch(a, offset, PER)
        if e2:
            err = e2
            continue
        if it2:
            cnt, items, used, err = c2, it2, a, None
            break
    if err and not items:
        log.info("Encar qidiruv %r: %s", text, err)
        return send(chat, t(lang, "es_fail", err=esc(err)))
    if not items:
        return send(chat, t(lang, "es_none", q=esc(text)))
    esq[uid] = {"q": used, "text": text}
    if len(esq) > 500:
        esq.pop(next(iter(esq)))
    xs = [es_item(it) for it in items]
    xs = [x for x in xs if x["id"] and x["title"]]
    send(chat, t(lang, "es_hdr", q=esc(text), n=cnt, a=offset + 1, b=offset + len(items)))
    with ThreadPoolExecutor(max_workers=5) as tp:
        imgs = list(tp.map(lambda x: fetch_image(x["photo"]) if x["photo"] else None, xs))
    seller = is_seller(uid)
    for x, img in zip(xs, imgs):
        msg = "Encar #%s %s %s" % (x["id"], x["title"], x["year"] or "")
        row = [{"text": t(lang, "es_mgr"), "url": "https://t.me/%s?text=%s" % (MANAGER, urllib.parse.quote(msg))}]
        kb_rows = [row]
        if seller:
            kb_rows.append([{"text": t(lang, "es_add"), "callback_data": "ei:%s" % x["id"]},
                            {"text": "🔗 Encar", "url": "https://fem.encar.com/cars/detail/%s" % x["id"]}])
        kb = ikb(kb_rows)
        cap = es_caption(x, lang)
        if not (img and send_photo_bytes(chat, img, cap, kb)):
            send(chat, cap, kb)
    if offset + len(items) < cnt:
        send(chat, "…", ikb([[{"text": t(lang, "es_more"), "callback_data": "es:%d" % (page + 1)}]]))


def es_diag(text):
    out = []
    for a in es_attempts(text):
        url = es_url(a, 0, 3)
        st, ct, body = http_get(url, ENC_HEADERS)
        if st != 200 or not body.strip():
            out.append("premium: HTTP %s %s" % (st, body[:120].decode("utf-8", "replace")))
            url = es_url(a, 0, 3, "general")
            st, ct, body = http_get(url, ENC_HEADERS)
        out.append("GET %s\nHTTP %s %s" % (url[:300], st, ct))
        if st == 200:
            try:
                j = json.loads(body.decode("utf-8"))
                res = j.get("SearchResults") or []
                out.append("Count=%s  natija=%d  keys=%s" % (j.get("Count"), len(res), ",".join(list(j)[:8])))
                if res:
                    out.append("birinchi: " + json.dumps(res[0], ensure_ascii=False)[:600])
                    out.append("parse: " + json.dumps(es_item(res[0]), ensure_ascii=False)[:300])
                    break
            except Exception as e:
                out.append("xato: %s" % e)
        else:
            out.append(body.decode("utf-8", "replace")[:200])
    return "\n".join(out)[:3500]



def need_reg(uid, reg, joined):
    return (getattr(config, "REGISTRATION", True) and reg is None and not is_admin(uid) and not is_seller(uid)
            and time.time() - (joined or 0) < 86400)


def reg_start(chat, uid, lang, payload=""):
    state[uid] = {"k": "reg", "step": "name", "payload": payload}
    u = q("SELECT name FROM users WHERE id=?", (uid,), one=True)
    kb = {"keyboard": [[{"text": u["name"]}]], "resize_keyboard": True} if u and u["name"] else None
    send(chat, t(lang, "reg_intro"), kb)


def reg_finish(chat, uid, lang, st, phone):
    ex("UPDATE users SET full_name=?, tg_user=?, phone=COALESCE(?, phone), reg=? WHERE id=?",
       (st.get("name"), st.get("tg_user") or "", phone, int(time.time()), uid))
    state.pop(uid, None)
    show_menu(chat, uid, lang, t(lang, "reg_done", n=esc(st.get("name") or "")) + "\n\n" + t(lang, "welcome"))
    u = q("SELECT * FROM users WHERE id=?", (uid,), one=True)
    for rid in ADMIN_IDS:
        rl = user_lang(rid)
        send(rid, t(rl, "reg_new", n=esc(st.get("name") or ""), u=("@" + esc(st["tg_user"])) if st.get("tg_user") else "—",
                    p=esc(phone or "—"), id=uid), write_kb(rl, uid, u))
    if st.get("payload"):
        start_arg(chat, uid, lang, st["payload"])


def reg_step(chat, uid, lang, st, m, text):
    step = st["step"]
    if step == "name":
        nm = re.sub(r"\s+", " ", text).strip()
        if not (2 <= len(nm) <= 40) or nm.startswith("/"):
            return send(chat, t(lang, "reg_name_bad"))
        st["name"] = nm
        st["step"] = "user"
        tu = q("SELECT username FROM users WHERE id=?", (uid,), one=True)
        tu = tu["username"] if tu else ""
        if tu:
            send(chat, t(lang, "reg_user_have", u=esc(tu)), {"keyboard": [[{"text": "@" + tu}]], "resize_keyboard": True})
        else:
            send(chat, t(lang, "reg_user_ask"), {"keyboard": [[{"text": "-"}]], "resize_keyboard": True})
        return
    if step == "user":
        v = text.strip().lstrip("@")
        if v in ("-", ""):
            v = ""
        elif not re.fullmatch(r"[A-Za-z0-9_]{5,32}", v):
            return send(chat, t(lang, "reg_user_bad"))
        st["tg_user"] = v
        st["step"] = "phone"
        send(chat, t(lang, "reg_phone"), {"keyboard": [[{"text": t(lang, "b_phone"), "request_contact": True}], [{"text": t(lang, "b_skip")}]],
                                          "resize_keyboard": True})
        return
    if step == "phone":
        if text == t(lang, "b_skip"):
            return reg_finish(chat, uid, lang, st, None)
        phone = (m.get("contact") or {}).get("phone_number") or text
        if len(re.sub(r"\D", "", phone or "")) < 7:
            return send(chat, t(lang, "lead_bad"))
        phone = phone.strip()[:20]
        if not phone.startswith("+") and m.get("contact"):
            phone = "+" + phone
        return reg_finish(chat, uid, lang, st, phone)



# ───────────────────────── EKSPORT NARX HISOBLAGICHI ─────────────────────────
COSTS_DEFAULT = {"fees": 300, "commission": 400,
                 "rates": {"eur": 1.08, "uzs": 12200, "rub": 85, "kzt": 520, "brv": 412000},
                 "dest": {"uz": {"freight": 2000, "duty": 25}, "kz": {"freight": 2400, "duty": 20}, "kg": {"freight": 2200, "duty": 15},
                          "tj": {"freight": 2500, "duty": 20}, "ru": {"freight": 1800, "duty": 40}}}


def _merge(a, b):
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            _merge(a[k], v)
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            a[k] = v
        elif isinstance(v, dict):
            a[k] = {kk: vv for kk, vv in v.items() if isinstance(vv, (int, float))}
    return a


def get_costs():
    c = json.loads(json.dumps(COSTS_DEFAULT))
    _merge(c, getattr(config, "EXPORT_COSTS", None))
    try:
        _merge(c, json.loads(kv_get("costs") or "{}"))
    except ValueError:
        pass
    return c


def set_cost(tokens, val):
    """['fees'] | ['commission'] | ['uz','freight'|'duty'] → kv ga yoziladi."""
    o = {}
    try:
        o = json.loads(kv_get("costs") or "{}")
    except ValueError:
        pass
    c = get_costs()
    if len(tokens) == 1 and tokens[0] in ("fees", "commission"):
        o[tokens[0]] = val
    elif len(tokens) == 2 and tokens[0] == "rate" and tokens[1] in c["rates"]:
        o.setdefault("rates", {})[tokens[1]] = val
    elif len(tokens) == 2 and tokens[0] in c["dest"] and tokens[1] in ("freight", "duty"):
        o.setdefault("dest", {}).setdefault(tokens[0], {})[tokens[1]] = val
    else:
        return False
    kv_set("costs", json.dumps(o))
    return True


def costs_text():
    c = get_costs()
    out = ["🧮 <b>Eksport hisob-kitob parametrlari</b> (USD)", "Korea xarajatlari (hujjat, yard, tekshiruv): <b>%s</b>" % c["fees"],
           "Sizning komissiyangiz: <b>%s</b>" % c["commission"], ""]
    for k, v in c["dest"].items():
        out.append("%s — yo'l haqi: <b>%s</b>, bojxona: <b>%s%%</b>" % (k.upper(), v["freight"], v["duty"]))
    r_ = c["rates"]
    out += ["", "Kurslar: 1 EUR=$%s, 1$=%s so'm, 1$=%s ₽, 1$=%s ₸, BRV=%s so'm" % (r_["eur"], r_["uzs"], r_["rub"], r_["kzt"], r_["brv"]),
            "<code>/setcost rate eur 1.1</code> (eur, uzs, rub, kzt, brv)",
            "ℹ️ UZ/RU/KZ/KG bojxona mashina yoshi va dvigatel hajmidan formula bilan hisoblanadi; «bojxona %» faqat TJ uchun.", "", "O'zgartirish:", "<code>/setcost fees 300</code>", "<code>/setcost commission 400</code>", "<code>/setcost uz freight 2300</code>",
            "<code>/setcost uz duty 25</code>", "", "Davlatlar: " + ", ".join(c["dest"])]
    return "\n".join(out)


# ───────────────────────── BUYURTMALAR (KUZATUV) ─────────────────────────
OST = {"uz": ["🛒 Sotib olindi", "🏭 Portga yetkazildi", "🚢 Kemada yo'lda", "🛃 Bojxonada", "✅ Yetib keldi"],
       "ru": ["🛒 Куплено", "🏭 Доставлено в порт", "🚢 В пути на судне", "🛃 На таможне", "✅ Прибыло"]}


def order_bar(st):
    return "●" * st + "○" * (5 - st)


def order_label(lang, st):
    return OST.get(lang, OST["uz"])[max(1, min(5, st)) - 1]


def find_user(arg):
    a = (arg or "").strip().lstrip("@")
    if a.isdigit():
        return q("SELECT * FROM users WHERE id=?", (int(a),), one=True)
    return q("SELECT * FROM users WHERE lower(username)=lower(?) OR lower(tg_user)=lower(?)", (a, a), one=True)


def order_admin_card(oid):
    o = q("SELECT * FROM orders WHERE id=?", (oid,), one=True)
    if not o:
        return "Buyurtma topilmadi", None
    u = q("SELECT * FROM users WHERE id=?", (o["user_id"],), one=True)
    text = "📦 <b>Buyurtma #%d</b>\n🚗 %s\n👤 %s\n%s %s" % (o["id"], esc(o["title"]), user_link(o["user_id"], u), order_bar(o["status"]), order_label("uz", o["status"]))
    rows = [[{"text": ("✔ " if i + 1 == o["status"] else "") + lab, "callback_data": "o:s:%d:%d" % (oid, i + 1)}] for i, lab in enumerate(OST["uz"])]
    return text, ikb(rows)


def create_order(uid, title):
    now = int(time.time())
    oid = ex("INSERT INTO orders(user_id,title,status,created,updated) VALUES(?,?,?,?,?)", (uid, title[:80], 1, now, now))
    lg = user_lang(uid)
    send(uid, t(lg, "o_new_c", car=esc(title[:80]), bar=order_bar(1), st=order_label(lg, 1)))
    return oid


def set_order_status(oid, st):
    o = q("SELECT * FROM orders WHERE id=?", (oid,), one=True)
    if not o or not (1 <= st <= 5):
        return False
    ex("UPDATE orders SET status=?, updated=? WHERE id=?", (st, int(time.time()), oid))
    lg = user_lang(o["user_id"])
    send(o["user_id"], t(lg, "o_upd_c", car=esc(o["title"]), bar=order_bar(st), st=order_label(lg, st)))
    if st == 5 and not o["review_asked"]:
        ex("UPDATE orders SET review_asked=1 WHERE id=?", (oid,))
        send(o["user_id"], t(lg, "o_done_c"), ikb([[{"text": "⭐" * n, "callback_data": "rv:%d:%d" % (oid, n)}] for n in range(5, 0, -1)]))
    return True


def orders_text(uid, lang):
    rows = q("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 15", (uid,))
    if not rows:
        return t(lang, "o_none")
    return t(lang, "o_head") + "".join(t(lang, "o_item", id=r["id"], car=esc(r["title"]), bar=order_bar(r["status"]), st=order_label(lang, r["status"])) for r in rows)


def public_name(u):
    nm = ((u["full_name"] if u and "full_name" in u.keys() and u["full_name"] else (u["name"] if u else "")) or "").split()
    if not nm:
        return "Mijoz"
    return nm[0][:20] + ((" " + nm[1][0].upper() + ".") if len(nm) > 1 and nm[1] else "")


def review_notify(rid):
    r = q("SELECT r.*, o.title FROM reviews r LEFT JOIN orders o ON o.id=r.order_id WHERE r.id=?", (rid,), one=True)
    if not r:
        return
    u = q("SELECT * FROM users WHERE id=?", (r["user_id"],), one=True)
    for a in ADMIN_IDS:
        send(a, "⭐ <b>Yangi fikr</b> (%d/5)\n👤 %s\n🚗 %s\n💬 %s" % (r["rating"], user_link(r["user_id"], u), esc(r["title"] or "—"), esc(r["text"] or "—")),
             ikb([[{"text": "✅ E'lon qilish", "callback_data": "rva:%d" % rid}, {"text": "🗑 Rad etish", "callback_data": "rvr:%d" % rid}]]))


def api_trust():
    st = q("SELECT COUNT(*) c FROM orders WHERE status=5", one=True)["c"]
    rv = q("SELECT r.*, o.title FROM reviews r LEFT JOIN orders o ON o.id=r.order_id WHERE r.approved=1 ORDER BY r.id DESC LIMIT 30")
    revs = []
    for r in rv:
        u = q("SELECT * FROM users WHERE id=?", (r["user_id"],), one=True)
        revs.append({"name": public_name(u), "rating": r["rating"], "text": r["text"] or "", "car": r["title"] or "",
                     "date": time.strftime("%Y-%m-%d", time.localtime(r["created"]))})
    avg = q("SELECT AVG(rating) a FROM reviews WHERE approved=1", one=True)["a"]
    sold = []
    for c in q("SELECT * FROM cars WHERE status='sold' ORDER BY id DESC LIMIT 24"):
        try:
            ph = json.loads(c["photos"] or "[]")
        except ValueError:
            ph = []
        ph = [f for f in ph if FID_RE.match(f)]
        sold.append({"title": c["title"], "year": c["year"], "img": ("img/" + ph[0]) if ph else ""})
    nsold = q("SELECT COUNT(*) c FROM cars WHERE status='sold'", one=True)["c"]
    return {"delivered": st, "sold_n": nsold, "reviews_n": len(revs), "avg": round(avg, 1) if avg else None, "reviews": revs, "sold": sold}


# ───────────────────────── TEKSHIRUV (INSPECTION) ─────────────────────────
PANEL_KEYS = {"후드": "hood", "프론트 휀더": "fender", "프론트휀더": "fender", "프론트펜더": "fender", "도어": "door", "프론트 도어": "door", "리어 도어": "door",
              "트렁크 리드": "trunk", "트렁크리드": "trunk", "라디에이터 서포트": "rad", "라디에이터서포트(볼트체결부품)": "rad", "루프 패널": "roof", "루프패널": "roof",
              "쿼터 패널": "quarter", "쿼터패널(리어휀더)": "quarter", "사이드실 패널": "sill", "사이드실패널": "sill", "프론트 패널": "fpanel", "리어 패널": "rpanel"}
_insp_cache = {}


def fetch_inspection(eid):
    """Encar tekshiruv ma'lumoti (avariya, ta'mir, almashtirilgan panellar). Topilmasa None."""
    c = _insp_cache.get(eid)
    if c and time.time() - c[0] < 1800:
        return c[1]
    st, ct, body = http_get("%s/v1/readside/inspection/vehicle/%d" % (ENCAR_API, eid), ENC_HEADERS)
    out = None
    if st == 200:
        try:
            j = json.loads(body.decode("utf-8"))
            d = (j.get("master") or {}).get("detail") or {}
            acc = d.get("accdient") if "accdient" in d else d.get("accident")
            simple = d.get("simpleRepair")
            panels = []
            for o in j.get("outers") or []:
                ttl = str(((o.get("type") or {}).get("title")) or "")[:30]
                codes = []
                for x in o.get("statusTypes") or []:
                    cd = str(x.get("code") or "")[:2].upper()
                    if cd:
                        codes.append(cd)
                if ttl and codes:
                    panels.append({"n": ttl, "k": PANEL_KEYS.get(ttl, ""), "s": codes})
            out = {"accident": acc if isinstance(acc, bool) else None, "simple": simple if isinstance(simple, bool) else None, "panels": panels[:20]}
        except (ValueError, AttributeError):
            out = None
    if len(_insp_cache) > 200:
        _insp_cache.clear()
    _insp_cache[eid] = (time.time(), out)
    return out


def api_encar_insp(eid):
    d = fetch_inspection(eid)
    if eid not in _cond_cache:
        try:
            fetch_encar(eid, 1)
        except Exception:
            pass
    cond = _cond_cache.get(eid)
    return {"ok": bool(d), "insp": d, "cond": cond, "url": "https://fem.encar.com/cars/detail/%d" % eid}


_cond_cache = {}


def encar_selftest():
    time.sleep(6)
    try:
        t0 = time.time()
        cnt, items, err = es_fetch(es_q(None, None, None, None), 0, 3)
        dt = time.time() - t0
        if err or not items:
            msg = "❌ Encar ishlamayapti: %s\n\n%s\n\nBu xabarni menga yuboring." % (err or "bo'sh javob", es_diag(""))
        else:
            msg = "✅ Encar ishlayapti: %d ta mashina (%s) — javob %.1f soniya" % (cnt, VERSION, dt)
        for a in sorted(ADMIN_IDS):
            send(a, "<pre>%s</pre>" % esc(msg[:3500]))
    except Exception as e:
        log.warning("selftest: %s", e)


def probe_url(url):
    if not url.startswith("https://"):
        return "Faqat https:// havola"
    h = dict(ENC_HEADERS); h.pop("Origin", None); h["Referer"] = url.split("/", 3)[0] + "//" + url.split("/", 3)[2] + "/"
    st, ct, body = http_get(url, h, 20)
    return "HTTP %s  %s  %d bayt\n%s" % (st, ct, len(body), body[:1500].decode("utf-8", "replace"))


def on_message(m):
    if m.get("chat", {}).get("type") != "private" or "from" not in m:
        return
    u = m["from"]; uid = u["id"]; chat = m["chat"]["id"]
    user, is_new = touch_user(u)
    lang = user["lang"] if user["lang"] in L else "uz"
    text = (m.get("text") or "").strip()

    # ── buyruqlar ──
    if text.startswith("/"):
        cmd, _, arg = text.partition(" ")
        cmd = cmd.split("@")[0].lower(); arg = arg.strip()
        state.pop(uid, None)
        if cmd == "/start":
            if is_new and arg:
                ex("UPDATE users SET src=? WHERE id=? AND src IS NULL", (arg.split("_")[0][:20], uid))
            if is_new:
                send(chat, "Tilni tanlang / Выберите язык:", ikb([[{"text": "🇺🇿 O'zbekcha", "callback_data": "lang:uz:" + arg[:40]},
                                                                  {"text": "🇷🇺 Русский", "callback_data": "lang:ru:" + arg[:40]}]]))
                return
            if need_reg(uid, user["reg"], user["joined"]):
                return reg_start(chat, uid, lang, arg)
            show_menu(chat, uid, lang, t(lang, "welcome"))
            start_arg(chat, uid, lang, arg)
        elif cmd == "/users" and is_admin(uid):
            send(chat, users_text(lang), ikb([[{"text": t(lang, "u_csv"), "callback_data": "uexp"}]]))
        elif cmd == "/id":
            send(chat, t(lang, "id", id=uid))
        elif cmd in ("/addseller", "/delseller") and is_admin(uid):
            if not arg.isdigit():
                return send(chat, t(lang, "seller_usage"))
            sid = int(arg)
            if cmd == "/addseller":
                ex("INSERT OR IGNORE INTO sellers(id,added) VALUES(?,?)", (sid, int(time.time())))
                send(chat, t(lang, "seller_added", id=sid))
                sl = user_lang(sid)
                send(sid, t(sl, "seller_hello"), main_kb(sid, sl))
            else:
                ex("DELETE FROM sellers WHERE id=?", (sid,))
                send(chat, t(lang, "seller_removed", id=sid))
        elif cmd == "/admin":
            if CLAIM["code"] and not ADMIN_IDS and CLAIM["tries"] < 5 and arg == CLAIM["code"]:
                ADMIN_IDS.add(uid)
                kv_set("admins", ",".join(str(x) for x in sorted(ADMIN_IDS)))
                CLAIM["code"] = None
                log.info("Admin bo'ldi: %s", uid)
                show_menu(chat, uid, lang, t(lang, "admin_ok"))
            elif CLAIM["code"] and not ADMIN_IDS:
                CLAIM["tries"] += 1
                send(chat, t(lang, "admin_bad"))
            else:
                show_menu(chat, uid, lang)
        elif cmd == "/encartest" and is_admin(uid):
            eid = encar_id_from_text(arg, loose=True)
            if not eid:
                return send(chat, "Masalan: /encartest 12345678  (Encar'dagi haqiqiy mashina raqami)")
            send(chat, "<pre>%s</pre>" % esc(encar_diag(eid)))
        elif cmd == "/encarq" and is_admin(uid):
            if not arg:
                return send(chat, "Masalan: /encarq sonata 2020")
            send(chat, "<pre>%s</pre>" % esc(es_diag(arg)))
        elif cmd == "/costs" and is_admin(uid):
            send(chat, costs_text())
        elif cmd == "/setcost" and is_admin(uid):
            p_ = arg.split()
            try:
                v_ = float(p_[-1]) if p_ else None
            except ValueError:
                v_ = None
            if v_ is None or v_ < 0 or v_ > 100000 or not set_cost([x.lower() for x in p_[:-1]], int(v_) if v_ == int(v_) else v_):
                return send(chat, "Masalan: <code>/setcost uz freight 2300</code>\n\n" + costs_text())
            send(chat, "✅ Saqlandi\n\n" + costs_text())
        elif cmd == "/neworder" and is_admin(uid):
            w_ = arg.split(None, 1)
            if len(w_) < 2:
                return send(chat, "Masalan: <code>/neworder @username Hyundai Tucson 2021</code>\nyoki: <code>/neworder 123456789 Kia K5</code>\n\nMijoz avval botga /start qilgan bo'lishi kerak.")
            cu = find_user(w_[0])
            if not cu:
                return send(chat, "❌ Mijoz topilmadi. U avval botga /start yozishi kerak.")
            oid_ = create_order(cu["id"], w_[1])
            tx_, kb_ = order_admin_card(oid_)
            send(chat, "✅ Buyurtma ochildi, mijozga xabar yuborildi.\n\n" + tx_, kb_)
        elif cmd == "/orders" and is_admin(uid):
            rs_ = q("SELECT * FROM orders ORDER BY id DESC LIMIT 15")
            if not rs_:
                return send(chat, "Buyurtmalar yo'q. Yaratish: <code>/neworder @username Mashina nomi</code>")
            send(chat, "📦 <b>Buyurtmalar</b> (bosing — holatni o'zgartirish):",
                 ikb([[{"text": "#%d %s — %s" % (r["id"], r["title"][:22], order_label("uz", r["status"])), "callback_data": "o:v:%d" % r["id"]}] for r in rs_]))
        elif cmd == "/qtest" and is_admin(uid):
            send(chat, t(lang, "es_wait"))
            forms = [("asos", es_q(None, None, None, None)), ("brend", es_q("현대", None, None, None)), ("brend+model", es_q("현대", "쏘나타", None, None)),
                     ("model '아이오닉 6'", es_q("현대", "아이오닉 6", None, None)), ("model 'IONIQ'", es_q("현대", "아이오닉", None, None)),
                     ("keyword", es_q("현대", None, None, None, keyword="아이오닉 6")), ("yoqilg'i 전기", es_q(None, None, None, None, fuel="전기")),
                     ("narx ..300", es_q(None, None, None, None, pmax=300)), ("yil", es_q(None, None, 2020, 2024))]
            out_ = []
            for nm, qs_ in forms:
                c_, it_, e_ = es_fetch(qs_, 0, 3, "ModifiedDate")
                out_.append("%-18s %s" % (nm, ("XATO " + e_[:40]) if e_ else "OK %d ta" % c_))
            send(chat, "<pre>%s</pre>" % esc("\n".join(out_)))
        elif cmd == "/inspect" and is_admin(uid):
            eid_ = encar_id_from_text(arg, loose=True)
            if not eid_:
                return send(chat, "Masalan: /inspect 12345678")
            _insp_cache.pop(eid_, None)
            st_, ct_, b_ = http_get("%s/v1/readside/inspection/vehicle/%d" % (ENCAR_API, eid_), ENC_HEADERS)
            send(chat, "<pre>%s</pre>" % esc(("HTTP %s\n%s\n\nparse: %s" % (st_, b_[:1200].decode("utf-8", "replace"), json.dumps(fetch_inspection(eid_), ensure_ascii=False)))[:3500]))
        elif cmd == "/probe" and is_admin(uid):
            if not arg:
                return send(chat, "Masalan: /probe https://api.encar.com/search/car/list/general?count=true&q=(And.Hidden.N._.CarType.A.)&sr=|ModifiedDate|0|2")
            send(chat, "<pre>%s</pre>" % esc(probe_url(arg.strip())[:3500]))
        elif cmd == "/backup" and is_admin(uid):
            send_document(chat, do_backup(), t(lang, "backup"))
        else:
            show_menu(chat, uid, lang, t(lang, "cancelled") if cmd == "/cancel" else None)
        return

    _st = state.get(uid)
    if _st and _st.get("k") == "reg":
        return reg_step(chat, uid, lang, _st, m, text)

    # ── menyu tugmalari ──
    act = BTN.get(text)
    if act:
        state.pop(uid, None)
        if act == "b_cancel":
            show_menu(chat, uid, lang, t(lang, "cancelled"))
        elif act == "b_cars":
            show_list(chat, uid, lang, "all")
        elif act == "b_search":
            state[uid] = {"k": "search"}
            send(chat, t(lang, "ask_search"))
        elif act == "b_esearch":
            state[uid] = {"k": "esearch"}
            send(chat, t(lang, "es_ask"), cancel_kb(lang))
        elif act == "b_fav":
            show_list(chat, uid, lang, "fav")
        elif act == "b_sub":
            state[uid] = {"k": "sub"}
            show_subs(chat, uid, lang)
        elif act == "b_calc":
            state[uid] = {"k": "calc"}
            send(chat, t(lang, "calc_ask"))
        elif act == "b_mgr":
            send(chat, t(lang, "mgr", u=MANAGER), ikb([[{"text": t(lang, "k_mgr"), "url": "https://t.me/" + MANAGER}]]))
        elif act == "b_orders":
            send(chat, orders_text(uid, lang))
        elif act == "b_app":
            if MINI["url"]:
                send(chat, t(lang, "app_open"), ikb([[{"text": L[lang]["b_app"], "web_app": {"url": MINI["url"]}}]]))
            else:
                send(chat, t(lang, "app_wait"))
        elif act == "b_lang":
            send(chat, "Tilni tanlang / Выберите язык:", ikb([[{"text": "🇺🇿 O'zbekcha", "callback_data": "lang:uz:"},
                                                              {"text": "🇷🇺 Русский", "callback_data": "lang:ru:"}]]))
        elif act in ("b_encar", "b_add", "b_mine", "b_leads", "b_stats") and is_seller(uid):
            if act == "b_encar":
                state[uid] = {"k": "encar"}
                send(chat, t(lang, "e_ask"), cancel_kb(lang))
            elif act == "b_add":
                state[uid] = {"k": "add", "photos": [], "data": None}
                send(chat, t(lang, "add_help"), cancel_kb(lang))
            elif act == "b_mine":
                show_list(chat, uid, lang, "mine")
            elif act == "b_leads":
                send(chat, leads_text(uid, lang))
            else:
                send(chat, stats_text(uid, lang))
        elif act == "b_users" and is_admin(uid):
            send(chat, users_text(lang), ikb([[{"text": t(lang, "u_csv"), "callback_data": "uexp"}]]))
        elif act in ("b_bc", "b_sellers") and is_admin(uid):
            if act == "b_bc":
                state[uid] = {"k": "bc"}
                send(chat, t(lang, "bc_ask"), cancel_kb(lang))
            else:
                rows = q("SELECT s.id, u.name, u.username FROM sellers s LEFT JOIN users u ON u.id=s.id ORDER BY s.added")
                lst = "\n".join("• <code>%s</code> %s %s" % (r["id"], esc(r["name"] or ""), ("@" + r["username"]) if r["username"] else "")
                                for r in rows) or t(lang, "sellers_none")
                send(chat, t(lang, "sellers", list=lst))
        else:
            show_menu(chat, uid, lang)
        return

    # ── holat bo'yicha ──
    st = state.get(uid)
    k = st["k"] if st else None

    if text and is_seller(uid):
        eid = encar_id_from_text(text, loose=k in ("add", "encar"))
        if eid:
            return do_encar_import(chat, uid, lang, eid)
        if "encar" in text.lower():
            return send(chat, t(lang, "e_fail", err="link"))
    if k == "encar":
        return send(chat, t(lang, "e_ask"))

    if k == "esearch" and text:
        return do_esearch(chat, uid, lang, text)

    if k == "add":
        added_photo = False
        with slock:
            if m.get("photo") and len(st["photos"]) < MAX_PHOTOS:
                st["photos"].append((m["message_id"], m["photo"][-1]["file_id"]))
                added_photo = True
            n = len(st["photos"])
        body = text or (m.get("caption") or "").strip()
        if body:
            if st.get("encar") and st["data"] and len([x for x in body.splitlines() if x.strip()]) < 4:
                return apply_override(chat, lang, st, body)
            data, err = parse_car(body)
            if err:
                return send(chat, t(lang, err))
            st["data"] = data
            send(chat, preview_text(st, lang), preview_kb(lang, data["dtype"]))
        elif added_photo and not m.get("media_group_id") and not st["data"]:
            send(chat, t(lang, "add_photo_ok", n=n))
        return

    if k == "bc":
        users_n = q("SELECT COUNT(*) FROM users WHERE blocked=0", one=True)[0]
        state[uid] = {"k": "bc2", "chat": chat, "mid": m["message_id"]}
        send(chat, t(lang, "bc_confirm", n=users_n),
             ikb([[{"text": t(lang, "k_send"), "callback_data": "bcy"}, {"text": t(lang, "b_cancel"), "callback_data": "x"}]]))
        return

    if k == "review":
        txt_ = re.sub(r"\s+", " ", text).strip()[:400]
        state.pop(uid, None)
        ex("UPDATE reviews SET text=? WHERE id=?", (txt_, st["id"]))
        review_notify(st["id"])
        return show_menu(chat, uid, lang, t(lang, "rv_thanks"))

    if k == "elead":
        phone = (m.get("contact") or {}).get("phone_number") or text
        if len(re.sub(r"\D", "", phone or "")) < 7:
            return send(chat, t(lang, "lead_bad"))
        phone = phone.strip()[:20]
        if not phone.startswith("+") and m.get("contact"):
            phone = "+" + phone
        ex("UPDATE users SET phone=? WHERE id=?", (phone, uid))
        ex("UPDATE eleads SET phone=? WHERE id=?", (phone, st["id"]))
        state.pop(uid, None)
        show_menu(chat, uid, lang, t(lang, "lead_ok"))
        u = q("SELECT * FROM users WHERE id=?", (uid,), one=True)
        for rid in ADMIN_IDS:
            rl = user_lang(rid)
            send(rid, t(rl, "el_phone", car=esc(st["car"]), name=user_link(uid, u), phone=esc(phone)), write_kb(rl, uid, u))
        return

    if k == "lead":
        phone = (m.get("contact") or {}).get("phone_number") or text
        if len(re.sub(r"\D", "", phone or "")) < 7:
            return send(chat, t(lang, "lead_bad"))
        phone = phone.strip()[:20]
        if not phone.startswith("+") and m.get("contact"):
            phone = "+" + phone
        ex("UPDATE users SET phone=? WHERE id=?", (phone, uid))
        state.pop(uid, None)
        car = get_car(st["car"])
        if not car:
            return show_menu(chat, uid, lang, t(lang, "no_car"))
        return make_lead(chat, uid, lang, car, phone)

    if k == "price":
        v = parse_price(text)
        car = get_car(st["car"])
        if v is None:
            return send(chat, t(lang, "calc_bad"))
        state.pop(uid, None)
        if not car or not can_manage(uid, car):
            return show_menu(chat, uid, lang, t(lang, "no_car"))
        old = car["price"]
        ex("UPDATE cars SET price=? WHERE id=?", (v, car["id"]))
        show_menu(chat, uid, lang, t(lang, "price_ok", p=price_str(v)))
        car = get_car(car["id"])
        send_card(chat, car, lang, uid, count_view=False)
        if v < old and car["status"] == "active":
            pool.submit(notify_price_drop, car, old)
        return

    if not text:
        if m.get("photo") and is_seller(uid):
            send(chat, t(lang, "photo_hint"))
        return

    if k == "calc":
        v = parse_price(text)
        return send(chat, calc_text(lang, v) if v else t(lang, "calc_bad"))

    if k == "sub":
        kw = re.sub(r"\s+", " ", text.lower())[:25]
        if q("SELECT COUNT(*) FROM subs WHERE user_id=?", (uid,), one=True)[0] >= 10:
            return send(chat, t(lang, "sub_max"))
        ex("INSERT OR IGNORE INTO subs(user_id,keyword) VALUES(?,?)", (uid, kw))
        return show_subs(chat, uid, lang, t(lang, "sub_added", k=esc(kw)) + "\n\n")

    # oddiy matn = qidiruv
    state.pop(uid, None)
    last_q[uid] = text[:40]
    show_list(chat, uid, lang, "q")


def notify_price_drop(car, old):
    try:
        for r in q("SELECT user_id FROM favs WHERE car_id=?", (car["id"],)):
            fu = r["user_id"]
            if fu == car["owner_id"]:
                continue
            fl = user_lang(fu)
            if send(fu, t(fl, "price_drop", old=won(old), new=won(car["price"]))) is not None:
                send_card(fu, car, fl, fu, count_view=False)
            time.sleep(0.05)
    except Exception:
        log.exception("notify_price_drop")


def broadcast(admin, lang, from_chat, mid):
    ok = bad = 0
    for r in q("SELECT id FROM users WHERE blocked=0"):
        if api("copyMessage", chat_id=r["id"], from_chat_id=from_chat, message_id=mid) is not None:
            ok += 1
        else:
            bad += 1
            if last_err()[0] == 403:
                ex("UPDATE users SET blocked=1 WHERE id=?", (r["id"],))
        time.sleep(0.05)
    send(admin, t(lang, "bc_done", ok=ok, bad=bad))


# ───────────────────────── TUGMALAR (callback) ─────────────────────────
def on_callback(cq):
    u = cq["from"]; uid = u["id"]
    user, _ = touch_user(u)
    lang = user["lang"] if user["lang"] in L else "uz"
    data = cq.get("data") or ""
    msg = cq.get("message") or {}
    chat = msg.get("chat", {}).get("id", uid)
    mid = msg.get("message_id")
    done = []

    def ans(text=None, alert=False):
        if done:
            return
        done.append(1)
        p = {"callback_query_id": cq["id"]}
        if text:
            p.update(text=text, show_alert=alert)
        api("answerCallbackQuery", _tries=2, **p)

    try:
        kind, _, rest = data.partition(":")

        if kind == "lang":
            new, _, payload = rest.partition(":")
            if new in L:
                lang = new
                ex("UPDATE users SET lang=? WHERE id=?", (lang, uid))
            ans()
            api("deleteMessage", chat_id=chat, message_id=mid)
            ur = q("SELECT reg, joined FROM users WHERE id=?", (uid,), one=True)
            if ur and need_reg(uid, ur["reg"], ur["joined"]):
                return reg_start(chat, uid, lang, payload)
            show_menu(chat, uid, lang, t(lang, "welcome"))
            start_arg(chat, uid, lang, payload)
            return

        if kind == "o" and is_admin(uid):
            ans()
            act_, _, rest2 = rest.partition(":")
            if act_ == "v" and rest2.isdigit():
                tx_, kb_ = order_admin_card(int(rest2))
                send(chat, tx_, kb_)
            elif act_ == "s":
                o_, _, n_ = rest2.partition(":")
                if o_.isdigit() and n_.isdigit() and set_order_status(int(o_), int(n_)):
                    tx_, kb_ = order_admin_card(int(o_))
                    api("editMessageText", chat_id=chat, message_id=mid, text="✅ Yangilandi, mijozga xabar yuborildi.\n\n" + tx_, parse_mode="HTML",
                        reply_markup=kb_, disable_web_page_preview=True)
            return

        if kind == "on" and is_admin(uid):
            ans()
            typ_, _, lid_ = rest.partition(":")
            if lid_.isdigit():
                if typ_ == "e":
                    r_ = q("SELECT * FROM eleads WHERE id=?", (int(lid_),), one=True)
                    uid2, title2 = (r_["user_id"], r_["title"]) if r_ else (None, None)
                else:
                    r_ = q("SELECT l.user_id, c.title FROM leads l LEFT JOIN cars c ON c.id=l.car_id WHERE l.id=?", (int(lid_),), one=True)
                    uid2, title2 = (r_["user_id"], r_["title"]) if r_ else (None, None)
                if uid2:
                    oid_ = create_order(uid2, title2 or "Mashina")
                    tx_, kb_ = order_admin_card(oid_)
                    send(chat, "✅ Buyurtma ochildi, mijozga xabar yuborildi.\n\n" + tx_, kb_)
            return

        if kind == "rv":
            ans()
            o_, _, n_ = rest.partition(":")
            if o_.isdigit() and n_.isdigit() and 1 <= int(n_) <= 5:
                od = q("SELECT * FROM orders WHERE id=? AND user_id=? AND status=5", (int(o_), uid), one=True)
                if od and not q("SELECT 1 FROM reviews WHERE order_id=?", (od["id"],), one=True):
                    rid_ = ex("INSERT INTO reviews(order_id,user_id,rating,created) VALUES(?,?,?,?)", (od["id"], uid, int(n_), int(time.time())))
                    state[uid] = {"k": "review", "id": rid_}
                    api("deleteMessage", chat_id=chat, message_id=mid)
                    send(chat, t(lang, "rv_text"), ikb([[{"text": t(lang, "rv_skip"), "callback_data": "rvs:%d" % rid_}]]))
            return

        if kind == "rvs":
            ans()
            if rest.isdigit() and q("SELECT 1 FROM reviews WHERE id=? AND user_id=?", (int(rest), uid), one=True):
                state.pop(uid, None)
                api("deleteMessage", chat_id=chat, message_id=mid)
                review_notify(int(rest))
                show_menu(chat, uid, lang, t(lang, "rv_thanks"))
            return

        if kind in ("rva", "rvr") and is_admin(uid):
            ans()
            if rest.isdigit():
                if kind == "rva":
                    ex("UPDATE reviews SET approved=1 WHERE id=?", (int(rest),))
                else:
                    ex("DELETE FROM reviews WHERE id=?", (int(rest),))
                api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=ikb([[{"text": "✅ E'lon qilindi" if kind == "rva" else "🗑 Rad etildi", "callback_data": "x"}]]))
            return

        if kind == "uexp":
            if not is_admin(uid):
                return ans()
            ans()
            send_document(chat, export_users(), t(lang, "u_csv_cap"))
            return

        if kind == "l":
            key, _, page = rest.partition(":")
            ans()
            text, kb = list_view(uid, lang, key, int(page) if page.isdigit() else 0)
            p = {"chat_id": chat, "message_id": mid, "text": text, "parse_mode": "HTML"}
            if kb:
                p["reply_markup"] = kb
            api("editMessageText", **p)
            return

        if kind == "us":
            ex("DELETE FROM subs WHERE user_id=? AND keyword=?", (uid, rest))
            ans(t(lang, "sub_removed"))
            subs = q("SELECT keyword FROM subs WHERE user_id=? ORDER BY keyword", (uid,))
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid,
                reply_markup=ikb([[{"text": "❌ " + s["keyword"], "callback_data": "us:" + s["keyword"]}] for s in subs]))
            return

        if kind == "es":
            ans()
            e = esq.get(uid)
            if not e or not rest.isdigit():
                return send(chat, t(lang, "q_expired"))
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=ikb([]))
            return do_esearch(chat, uid, lang, e["text"], int(rest), e["q"])

        if kind == "esq":
            ans()
            return do_esearch(chat, uid, lang, last_q.get(uid, ""))

        if kind == "ei":
            if not is_seller(uid) or not rest.isdigit():
                return ans()
            ans()
            return do_encar_import(chat, uid, lang, int(rest))

        if kind == "x":
            state.pop(uid, None)
            ans()
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=ikb([]))
            show_menu(chat, uid, lang, t(lang, "cancelled"))
            return

        if kind == "pub":
            st = state.get(uid)
            if not st or st.get("k") != "add" or not st.get("data") or not is_seller(uid):
                return ans(t(lang, "add_need_text"), True)
            if not st["data"].get("dtype"):
                return ans(t(lang, "e_pick_dtype"), True)
            if not st["data"].get("price"):
                return ans(t(lang, "e_need_price"), True)
            state.pop(uid, None)
            ans()
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=ikb([]))
            car, n, s = publish(uid, st)
            show_menu(chat, uid, lang, t(lang, "pub_ok", id=car["id"], n=n, s=s))
            send_card(chat, car, lang, uid, count_view=False)
            return

        if kind == "et":
            st = state.get(uid)
            if not st or st.get("k") != "add" or not st.get("data") or not is_seller(uid):
                return ans(t(lang, "add_need_text"), True)
            if rest in DT:
                st["data"]["dtype"] = rest
            ans()
            api("editMessageText", chat_id=chat, message_id=mid, text=preview_text(st, lang), parse_mode="HTML",
                reply_markup=preview_kb(lang, st["data"]["dtype"]))
            return

        if kind == "bcy":
            st = state.get(uid)
            if not st or st.get("k") != "bc2" or not is_admin(uid):
                return ans()
            state.pop(uid, None)
            ans()
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=ikb([]))
            show_menu(chat, uid, lang, t(lang, "bc_start"))
            threading.Thread(target=broadcast, args=(uid, lang, st["chat"], st["mid"]), daemon=True).start()
            return

        if kind in ("c", "f", "p", "r", "s", "e", "d", "dy", "c0"):
            car = get_car(rest)
            if not car:
                return ans(t(lang, "no_car"), True)
            cid = car["id"]

            if kind == "c":
                ans()
                send_card(chat, car, lang, uid)
            elif kind == "f":
                if q("SELECT 1 FROM favs WHERE user_id=? AND car_id=?", (uid, cid), one=True):
                    ex("DELETE FROM favs WHERE user_id=? AND car_id=?", (uid, cid))
                    ans(t(lang, "fav_off"))
                else:
                    ex("INSERT OR IGNORE INTO favs(user_id,car_id) VALUES(?,?)", (uid, cid))
                    ans(t(lang, "fav_on"))
                api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=car_kb(car, lang, uid))
            elif kind == "p":
                ans()
                photos = json.loads(car["photos"] or "[]")[:MAX_PHOTOS]
                if len(photos) > 1:
                    media = [{"type": "photo", "media": fid} for fid in photos]
                    media[0]["caption"] = "%s — %s" % (car_title(car), price_str(car["price"]))
                    api("sendMediaGroup", chat_id=chat, media=media)
            elif kind == "r":
                if car["status"] != "active":
                    return ans(t(lang, "sold"), True)
                ans()
                if user["phone"]:
                    make_lead(chat, uid, lang, car, user["phone"])
                else:
                    state[uid] = {"k": "lead", "car": cid}
                    send(chat, t(lang, "lead_ask", car=esc(car_title(car))), cancel_kb(lang, phone=True))
            else:
                if not can_manage(uid, car):
                    return ans(t(lang, "no_rights"), True)
                if kind == "s":
                    ex("UPDATE cars SET status=? WHERE id=?", ("sold" if car["status"] == "active" else "active", cid))
                    ans()
                    refresh_card(msg, get_car(cid), lang, uid)
                elif kind == "e":
                    ans()
                    state[uid] = {"k": "price", "car": cid}
                    send(chat, t(lang, "price_ask", id=cid), cancel_kb(lang))
                elif kind == "d":
                    ans()
                    api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=ikb([[
                        {"text": t(lang, "k_yes_del"), "callback_data": "dy:%s" % cid},
                        {"text": t(lang, "k_no"), "callback_data": "c0:%s" % cid}]]))
                elif kind == "c0":
                    ans()
                    api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup=car_kb(car, lang, uid))
                elif kind == "dy":
                    ex("UPDATE cars SET status='deleted' WHERE id=?", (cid,))
                    ex("DELETE FROM favs WHERE car_id=?", (cid,))
                    ans(t(lang, "deleted"))
                    body = "%s\n<s>%s</s>" % (t(lang, "deleted"), esc(car_title(car)))
                    if msg.get("photo"):
                        api("editMessageCaption", chat_id=chat, message_id=mid, caption=body, parse_mode="HTML")
                    else:
                        api("editMessageText", chat_id=chat, message_id=mid, text=body, parse_mode="HTML")
            return
    finally:
        ans()


# ───────────────────────── FON ISHLARI ─────────────────────────
def do_backup():
    bdir = os.path.join(BASE, "backups")
    os.makedirs(bdir, exist_ok=True)
    path = os.path.join(bdir, "autohub_%s.db" % time.strftime("%Y%m%d_%H%M"))
    with _dblock:
        dst = sqlite3.connect(path)
        _db.backup(dst)
        dst.close()
    files = sorted(f for f in os.listdir(bdir) if f.endswith(".db"))
    for f in files[:-7]:
        try: os.remove(os.path.join(bdir, f))
        except OSError: pass
    return path


def feed_warm():
    """Bosh sahifa lentasini oldindan yuklab, keshda tayyor tutadi (katalog tez ochilishi uchun)."""
    time.sleep(8)
    while True:
        try:
            for srt in ("ModifiedDate",):
                a = es_attempts2("", "", "", None, None)[0]
                es_fetch(a, 0, 10, srt)
        except Exception as e:
            log.warning("feed_warm: %s", e)
        time.sleep(240)


def scheduler():
    next_try = 0
    while True:
        try:
            if time.time() - _rates.get("_ts", 0) > 3600 and time.time() >= next_try:
                if not refresh_rates():
                    next_try = time.time() + 600      # internet yo'q — 10 daqiqadan keyin qayta
            day = time.strftime("%Y-%m-%d")
            if kv_get("backup_day") != day:
                do_backup()
                prune_cache()
                kv_set("backup_day", day)
            if time.localtime().tm_hour >= 21 and kv_get("report_day") != day:
                kv_set("report_day", day)
                for a in ADMIN_IDS:
                    al = user_lang(a)
                    send(a, t(al, "report") + "\n" + stats_text(a, al).split("\n", 1)[1])
        except Exception:
            log.exception("scheduler")
        time.sleep(60)


_hits = defaultdict(lambda: deque(maxlen=25))


def flooding(uid):
    d = _hits[uid]
    now = time.time()
    d.append(now)
    return len(d) == 25 and now - d[0] < 10


def handle(up):
    try:
        if "message" in up:
            if not flooding(up["message"].get("from", {}).get("id", 0)):
                on_message(up["message"])
        elif "callback_query" in up:
            if not flooding(up["callback_query"]["from"]["id"]):
                on_callback(up["callback_query"])
            else:
                api("answerCallbackQuery", _tries=1, callback_query_id=up["callback_query"]["id"])
    except Exception:
        log.exception("Xato (update %s)", up.get("update_id"))


# ───────────────────────── MINI APP (veb-katalog) ─────────────────────────
MINI = {"url": None}
CACHE_DIR = os.path.join(BASE, "cache")
FID_RE = re.compile(r"^[A-Za-z0-9_-]{2,250}$")


def api_cars_json():
    rate = _rates["KRW"]
    out = []
    for c in q("SELECT * FROM cars WHERE status='active' ORDER BY id DESC LIMIT 300"):
        try:
            photos = json.loads(c["photos"] or "[]")
        except ValueError:
            photos = []
        try:
            e = json.loads(cget(c, "extra") or "{}")
        except ValueError:
            e = {}
        out.append({"id": c["id"], "title": c["title"], "year": c["year"], "price_krw": c["price"],
                    "price_usd": int(round(c["price"] / rate / 10.0) * 10), "type": c["dtype"], "km": c["km"],
                    "fuel": e.get("fuel"), "trans": e.get("trans"), "color": e.get("color"), "cc": e.get("cc"),
                    "note": c["note"] or "", "images": ["img/" + f for f in photos if FID_RE.match(f)],
                    "manager": mgr_for(c["owner_id"])})
    return {"bot": BOT.get("username", ""), "manager": MANAGER, "rate": int(round(rate)), "cars": out}


def img_bytes(fid):
    """Mashina rasmini Telegramdan olib beradi (token oshkor bo'lmaydi). Faqat bazadagi rasmlar."""
    if not FID_RE.match(fid):
        return None
    path = os.path.join(CACHE_DIR, fid)
    if os.path.isfile(path):
        with open(path, "rb") as f:
            return f.read()
    if not q("SELECT 1 FROM cars WHERE status!='deleted' AND instr(photos, ?) > 0 LIMIT 1", ('"%s"' % fid,), one=True):
        return None
    try:
        info = api("getFile", _tries=2, file_id=fid)
        if not info or not info.get("file_path"):
            return None
        url = "%s://%s/file/bot%s/%s" % ("https" if API_TLS else "http", API_HOST, TOKEN, info["file_path"])
        st, ct, body = http_get(url, {"User-Agent": "autohub"}, timeout=30)
        if st != 200 or not body:
            return None
        os.makedirs(CACHE_DIR, exist_ok=True)
        tmp = "%s.tmp%d" % (path, threading.get_ident())
        with open(tmp, "wb") as f:
            f.write(body)
        os.replace(tmp, path)
        return body
    finally:
        _drop()


def prune_cache(limit=400 * 1024 * 1024, keep=300 * 1024 * 1024):
    try:
        files = [os.path.join(CACHE_DIR, f) for f in os.listdir(CACHE_DIR)]
        files = sorted(((os.path.getmtime(f), os.path.getsize(f), f) for f in files if os.path.isfile(f)))
        total = sum(x[1] for x in files)
        if total <= limit:
            return
        for _, size, f in files:        # eng eskilaridan boshlab o'chiramiz
            if total <= keep:
                break
            os.remove(f)
            total -= size
    except OSError:
        pass


_enc_hits = []


def es_fallback(mf, mg, text, fuel, pmax, sort, page, per):
    """Asosiy so'rov xato bersa yoki bo'sh qaytsa: murakkab filtrlarni (yoqilg'i, narx, model guruhi) so'rovdan olib tashlab,
    natijani o'zimiz saralaymiz. (count, items, xato)"""
    def keep(it):
        if fuel and str(it.get("FuelType") or "") != fuel:
            return False
        if pmax:
            try:
                if float(it.get("Price") or 0) > pmax:
                    return False
            except (TypeError, ValueError):
                return False
        if mg and not text:
            m = re.sub(r"\s+", "", str(it.get("Model") or "") + str(it.get("Badge") or "")).lower()
            if re.sub(r"\s+", "", mg).lower() not in m:
                return False
        return True
    forms = []
    if mg:
        forms.append(es_q(mf or None, mg, None, None))
        forms.append(es_q(mf or None, None, None, None, keyword=mg))
    if mf:
        forms.append(es_q(mf, None, None, None))
    if text:
        forms.append(es_q(mf or None, None, None, None, keyword=text[:30]))
    if not forms:
        forms.append(es_q(mf or None, None, None, None))
    err = None
    seen = []
    for q_ in forms:
        if q_ in seen:
            continue
        seen.append(q_)
        c, it, e = es_fetch(q_, 0, 60, sort)
        if e:
            err = e
            continue
        flt = [x for x in it if keep(x)]
        if flt:
            return len(flt), flt[page * per:(page + 1) * per], None
    return 0, [], err


def api_encar(p, page):
    """Mini App uchun Encar'dan jonli ro'yxat. Suiiste'moldan himoya: daqiqasiga ko'pi bilan 60 ta yangi so'rov."""
    now = time.time()
    _enc_hits[:] = [x for x in _enc_hits if now - x < 60]
    if len(_enc_hits) >= 60:
        return {"error": "busy", "count": 0, "items": []}
    _enc_hits.append(now)
    mf, mg = es_clean(p.get("mf")), es_clean(p.get("mg"))
    text = re.sub(r"\s+", " ", p.get("q") or "").strip()[:60]
    fuel = p.get("fuel") if p.get("fuel") in ES_FUELS else None
    pm = p.get("pmax") or ""
    pmax = int(pm) if pm.isdigit() and 0 < int(pm) <= 100000 else None
    sort = p.get("sort") if p.get("sort") in ES_SORTS else "ModifiedDate"
    PER = 10
    err, cnt, items = None, 0, []
    for a in es_attempts2(mf, mg, text, fuel, pmax):
        c2, it2, e2 = es_fetch(a, page * PER, PER, sort)
        if e2:
            err = e2
            continue
        if it2:
            cnt, items, err = c2, it2, None
            break
    if not items and (fuel or pmax or mg):
        c3, it3, e3 = es_fallback(mf, mg, text, fuel, pmax, sort, page, PER)
        if it3:
            cnt, items, err = c3, it3, None
        elif e3 and not err:
            err = e3
    if err and not items:
        return {"error": err, "count": 0, "items": []}
    rate = _rates["KRW"]
    out = []
    for it in items:
        x = es_item(it)
        if not (x["id"] and x["title"]):
            continue
        p = x["price"] * (1 + ES_MARKUP / 100.0) if x["price"] else None
        out.append({"id": x["id"], "title": x["title"], "badge": x["badge"], "year": x["year"], "km": x["km"], "fuel": x["fuel"],
                    "price_krw": int(p) if p else None, "price_usd": int(round(p / rate / 10.0) * 10) if p else None,
                    "img": ("eimg?p=" + urllib.parse.quote(x["photo"], safe="")) if x["photo"] else "",
                    "imgd": img_direct(x["photo"]) if x["photo"] else ""})
    return {"error": None, "count": cnt, "page": page, "per": PER, "items": out, "manager": MANAGER, "bot": BOT.get("username", "")}


_det_cache = {}


def img_direct(path):
    """Brauzer rasmni to'g'ridan-to'g'ri Encar CDN'dan oladi (telefon tunnelidan o'tmaydi → ancha tez)."""
    if not path or not EP_RE.match(path):
        return ""
    base = _img_base[0] or (IMG_BASES[0] if IMG_BASES else "")
    return (base + (path if path.startswith("/") else "/" + path)) if base.startswith("https://") else ""


def api_encar_detail(eid):
    c = _det_cache.get(eid)
    if c and time.time() - c[0] < 600:
        return c[1]
    now = time.time()
    _enc_hits[:] = [x for x in _enc_hits if now - x < 60]
    if len(_enc_hits) >= 60:
        return {"error": "busy"}
    _enc_hits.append(now)
    res, err = fetch_encar(eid, 30)
    if err:
        return {"error": err}
    d = res["draft"]
    try:
        ex_ = json.loads(d.get("extra") or "{}")
    except ValueError:
        ex_ = {}
    p = res["enc_price"] * (1 + ES_MARKUP / 100.0) if res["enc_price"] else None
    rate = _rates["KRW"]
    out = {"error": None, "id": eid, "title": d["title"], "year": d["year"], "km": d["km"], "fuel": ex_.get("fuel"), "trans": ex_.get("trans"),
           "color": ex_.get("color"), "cc": ex_.get("cc"), "price_krw": int(p) if p else None,
           "price_usd": int(round(p / rate / 10.0) * 10) if p else None,
           "images": ["eimg?p=" + urllib.parse.quote(x, safe="") for x in res["paths"]],
           "imagesd": [img_direct(x) for x in res["paths"]], "dealer": res.get("dealer") or {},
           "url": "https://fem.encar.com/cars/detail/%d" % eid, "manager": MANAGER, "bot": BOT.get("username", "")}
    if len(_det_cache) > 100:
        _det_cache.clear()
    _det_cache[eid] = (time.time(), out)
    return out


EP_RE = re.compile(r"^/?[A-Za-z0-9_./-]{5,200}$")


def enc_img_bytes(path):
    """Encar rasmini (brauzer to'g'ridan-to'g'ri ocholmaydi: Referer talab qilinadi) olib beradi. Diskda saqlanadi."""
    if not EP_RE.match(path) or ".." in path or not re.search(r"\.(jpe?g|png|webp)$", path, re.I):
        return None
    import hashlib
    f = os.path.join(CACHE_DIR, "e_" + hashlib.sha1(path.encode()).hexdigest())
    if os.path.isfile(f):
        with open(f, "rb") as fh:
            return fh.read()
    body = fetch_image(path)
    if body:
        os.makedirs(CACHE_DIR, exist_ok=True)
        tmp = "%s.tmp%d" % (f, threading.get_ident())
        with open(tmp, "wb") as fh:
            fh.write(body)
        os.replace(tmp, f)
    return body


class Web(BaseHTTPRequestHandler):
    server_version = "AutoHub"
    protocol_version = "HTTP/1.1"
    timeout = 60

    def log_message(self, *a):
        pass

    def _out(self, code, body, ctype, cache="no-store"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            path = urllib.parse.urlparse(self.path).path
            if path in ("/", "/index.html"):
                f = os.path.join(BASE, "webapp", "index.html")
                if not os.path.isfile(f):
                    return self._out(404, "webapp/index.html topilmadi", "text/plain; charset=utf-8")
                with open(f, "rb") as fh:
                    return self._out(200, fh.read(), "text/html; charset=utf-8", "no-cache")
            if path == "/api/cars":
                return self._out(200, json.dumps(api_cars_json(), ensure_ascii=False), "application/json; charset=utf-8")
            if path == "/api/costs":
                return self._out(200, json.dumps(get_costs()), "application/json")
            if path == "/api/trust":
                return self._out(200, json.dumps(api_trust(), ensure_ascii=False), "application/json; charset=utf-8")
            if path == "/api/encar_insp":
                qd = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
                i = qd.get("id", "")
                if not (i.isdigit() and 6 <= len(i) <= 10):
                    return self._out(400, "{}", "application/json")
                return self._out(200, json.dumps(api_encar_insp(int(i)), ensure_ascii=False), "application/json; charset=utf-8")
            if path == "/api/hit":
                kv_incr("v:" + time.strftime("%Y%m%d"))
                kv_incr("v:all")
                return self._out(200, "ok", "text/plain")
            if path == "/api/encar":
                qd = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
                pg = qd.get("page") or "0"
                return self._out(200, json.dumps(api_encar(qd, int(pg) if pg.isdigit() and int(pg) < 50 else 0), ensure_ascii=False),
                                 "application/json; charset=utf-8")
            if path == "/api/encar_detail":
                qd = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
                i = qd.get("id", "")
                if not (i.isdigit() and 6 <= len(i) <= 10):
                    return self._out(400, "{}", "application/json")
                return self._out(200, json.dumps(api_encar_detail(int(i)), ensure_ascii=False), "application/json; charset=utf-8")
            if path == "/eimg":
                qd = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                data = enc_img_bytes((qd.get("p") or [""])[0])
                if not data:
                    return self._out(404, "not found", "text/plain")
                return self._out(200, data, "image/png" if data[:4] == b"\x89PNG" else "image/jpeg", "public, max-age=86400")
            if path.startswith("/img/"):
                data = img_bytes(urllib.parse.unquote(path[5:]))
                if not data:
                    return self._out(404, "not found", "text/plain")
                return self._out(200, data, "image/png" if data[:4] == b"\x89PNG" else "image/jpeg", "public, max-age=604800, immutable")
            if path == "/health":
                return self._out(200, "ok", "text/plain")
            self._out(404, "not found", "text/plain")
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            log.exception("web")
            try:
                self._out(500, "error", "text/plain")
            except Exception:
                pass


def _do_post(self):
    try:
        path = urllib.parse.urlparse(self.path).path
        n = int(self.headers.get("Content-Length") or 0)
        if path != "/api/lead" or n <= 0 or n > 6000:
            return self._out(404, "not found", "text/plain")
        body = json.loads(self.rfile.read(n).decode("utf-8"))
        return self._out(200, json.dumps(web_lead(body)), "application/json")
    except (BrokenPipeError, ConnectionResetError):
        pass
    except Exception:
        log.exception("web post")
        try:
            self._out(500, '{"ok":false}', "application/json")
        except Exception:
            pass


Web.do_POST = _do_post


def set_public(url):
    changed = url != MINI["url"]
    MINI["url"] = url
    log.info("Mini App manzili: %s", url)
    api("setChatMenuButton", menu_button={"type": "web_app", "text": "🚗 Katalog", "web_app": {"url": url}})
    if url != kv_get("mini_url"):
        kv_set("mini_url", url)
        threading.Thread(target=refresh_keyboards, daemon=True).start()


def refresh_keyboards():
    """Manzil o'zgarganda so'nggi 3 kunda faol mijozlarning menyu tugmasini jimgina yangilaydi (eski tugma ochilmay qolmasligi uchun)."""
    time.sleep(2)
    rows = q("SELECT id, lang FROM users WHERE blocked=0 AND seen>? ORDER BY seen DESC LIMIT 300", (int(time.time()) - 3 * 86400,))
    for r in rows:
        lg = r["lang"] if r["lang"] in L else "uz"
        try:
            send(r["id"], t(lg, "app_upd"), main_kb(r["id"], lg), disable_notification=True)
        except Exception:
            pass
        time.sleep(0.06)


def announce_when_ready(url):
    """Yangi tunnel manzili telefonda aniq ochilgandan keyingina e'lon qilinadi (ERR_NAME_NOT_RESOLVED bo'lmasligi uchun)."""
    if not os.environ.get("CLOUDFLARED_BIN"):
        import socket
        host = url.split("//", 1)[1]
        t0 = time.time()
        while time.time() - t0 < 150:
            try:
                socket.getaddrinfo(host, 443)
                st, _, _ = http_get(url + "/health", {"User-Agent": "Mozilla/5.0"}, 10)
                if st == 200:
                    break
            except Exception:
                pass
            time.sleep(4)
        else:
            log.warning("Tunnel manzili hali ochilmayapti: %s (baribir e'lon qilinadi)", url)
        log.info("Tunnel tayyor (%.0f soniya)", time.time() - t0)
    if url != MINI["url"]:
        set_public(url)


def tunnel_watchdog(cur):
    """Tunnel manzili ochilmay qolsa (DNS/ulanish) o'zi qayta ochib, yangi manzilni e'lon qiladi."""
    import socket
    fails, last_restart = 0, 0.0
    while True:
        time.sleep(45)
        url = MINI.get("url") or ""
        p = cur.get("proc")
        if not url or "trycloudflare.com" not in url or not p or p.poll() is not None:
            fails = 0
            continue
        ok = False
        try:
            socket.getaddrinfo(url.split("//", 1)[1], 443)
            st, _, _ = http_get(url + "/health", {"User-Agent": "Mozilla/5.0"}, 10)
            ok = st == 200
        except Exception:
            ok = False
        fails = 0 if ok else fails + 1
        if fails >= 4 and time.time() - last_restart > 300:
            log.warning("Tunnel manzili javob bermayapti (%s) — qayta ochilmoqda", url)
            last_restart, fails = time.time(), 0
            try:
                p.terminate()
            except Exception:
                pass


def tunnel_loop(port):
    """cloudflared orqali telefonni internetga ochadi (domen/server kerak emas). Manzil har safar yangi bo'ladi."""
    binp = os.environ.get("CLOUDFLARED_BIN") or shutil.which("cloudflared")
    if not binp:
        log.info("Mini App: cloudflared topilmadi (Termuxda: pkg install cloudflared). Bot ishlayveradi, faqat veb-katalog ochilmaydi.")
        return
    delay = 5
    cur = {"proc": None}
    threading.Thread(target=tunnel_watchdog, args=(cur,), daemon=True).start()
    while True:
        try:
            proc = subprocess.Popen([binp, "tunnel", "--url", "http://127.0.0.1:%d" % port, "--no-autoupdate"],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            cur["proc"] = proc
            for line in proc.stdout:
                m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
                if m:
                    delay = 5
                    if m.group(0) != MINI["url"]:
                        threading.Thread(target=announce_when_ready, args=(m.group(0),), daemon=True).start()
            proc.wait()
        except Exception:
            log.exception("tunnel")
        log.warning("Tunnel to'xtadi, %d soniyadan keyin qayta ochiladi", delay)
        time.sleep(delay)
        delay = min(delay * 2, 120)


def named_tunnel_loop(token):
    """O'z domeningiz bilan doimiy Cloudflare tunnel (config.py: CF_TUNNEL_TOKEN + PUBLIC_URL)."""
    binp = os.environ.get("CLOUDFLARED_BIN") or shutil.which("cloudflared")
    if not binp:
        log.warning("cloudflared topilmadi (pkg install cloudflared)")
        return
    delay = 5
    while True:
        try:
            p = subprocess.Popen([binp, "tunnel", "--no-autoupdate", "run", "--token", token], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            p.wait()
        except Exception:
            log.exception("named tunnel")
        log.warning("Doimiy tunnel to'xtadi, %d soniyadan keyin qayta ochiladi", delay)
        time.sleep(delay)
        delay = min(delay * 2, 120)


def start_web():
    if not MINIAPP:
        return
    try:
        srv = ThreadingHTTPServer((MINIAPP_HOST, MINIAPP_PORT), Web)
    except OSError as e:
        log.warning("Mini App serveri ochilmadi (port %s band?): %s", MINIAPP_PORT, e)
        return
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log.info("Mini App serveri: http://%s:%s", MINIAPP_HOST, MINIAPP_PORT)
    if PUBLIC_URL:
        if PUBLIC_URL.startswith("https://"):
            set_public(PUBLIC_URL)
            tok = (getattr(config, "CF_TUNNEL_TOKEN", "") or "").strip()
            if tok:
                threading.Thread(target=named_tunnel_loop, args=(tok,), daemon=True).start()
        else:
            log.warning("PUBLIC_URL https:// bilan boshlanishi kerak")
    else:
        threading.Thread(target=tunnel_loop, args=(MINIAPP_PORT,), daemon=True).start()


def kill_old_instances():
    """Shu papkada ishlayotgan eski bot / start.sh nusxalarini to'xtatadi (bitta token = bitta nusxa)."""
    if not os.path.isdir("/proc"):
        return
    me, skip = os.getpid(), set()
    pid = me
    for _ in range(12):                       # o'zimiz va ota-ona jarayonlarni (yangi start.sh) tegmaymiz
        skip.add(pid)
        try:
            with open("/proc/%d/stat" % pid) as f:
                pid = int(f.read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
        if pid <= 1:
            break
    found = {"sh": [], "py": []}
    for name in os.listdir("/proc"):
        if not name.isdigit() or int(name) in skip:
            continue
        p = int(name)
        try:
            if os.path.realpath("/proc/%d/cwd" % p) != os.path.realpath(BASE):
                continue
            with open("/proc/%d/cmdline" % p, "rb") as f:
                args = [a.decode("utf-8", "replace") for a in f.read().split(b"\0") if a]
        except OSError:
            continue
        if len(args) < 2:
            continue
        exe = os.path.basename(args[0])
        if exe.startswith("python") and any(os.path.basename(a) == "bot.py" for a in args[1:]):
            found["py"].append(p)
        elif exe in ("bash", "sh", "dash") and any(os.path.basename(a) == "start.sh" for a in args[1:]):
            found["sh"].append(p)
    killed = []
    for group in (found["sh"], found["py"]):  # avval start.sh sikli (u botni qayta ko'tarib yubormasin), keyin bot
        for p in group:
            try:
                os.kill(p, 15)
                killed.append(p)
            except OSError:
                pass
    if killed:
        log.warning("Eski nusxa to'xtatildi: %s", killed)
        time.sleep(3)
        for p in killed:
            try:
                os.kill(p, 9)
            except OSError:
                pass


pool = ThreadPoolExecutor(max_workers=8)
BOT = {}


def main():
    if not TOKEN or "BU_YERGA" in TOKEN or ":" not in TOKEN:
        print("\n❗ config.py faylida BOT_TOKEN ni yozing (@BotFather dan olinadi).\n")
        sys.exit(1)
    _local.timeout = 50
    kill_old_instances()
    load_rates()
    for x in (kv_get("admins", "") or "").split(","):
        if x.strip().isdigit():
            ADMIN_IDS.add(int(x))
    if not ADMIN_IDS:
        CLAIM["code"] = "%06d" % secrets.randbelow(10 ** 6)
        line = "ADMIN YO'Q  →  Telegramda botga yozing:   /admin %s" % CLAIM["code"]
        print("\n" + "=" * 56 + "\n" + line + "\n" + "=" * 56 + "\n")
        log.warning(line)
    while True:
        me = api("getMe", _tries=1)
        if me:
            BOT.update(me)
            break
        if last_err()[0] in (401, 404):
            print("\n❗ BOT_TOKEN noto'g'ri. config.py ni tekshiring.\n")
            sys.exit(1)
        log.info("Internet kutilmoqda…")
        time.sleep(5)
    api("setMyCommands", commands=[{"command": "start", "description": "Menyu / Меню"}, {"command": "id", "description": "ID"}])
    if not getattr(config, "KEEP_MINI_APP_BUTTON", False):
        # eski «Katalog / Qidiruv» Mini App tugmasini oddiy menyu tugmasiga almashtiradi
        api("setChatMenuButton", menu_button={"type": "commands"})
    start_web()
    threading.Thread(target=scheduler, daemon=True).start()
    threading.Thread(target=encar_selftest, daemon=True).start()
    threading.Thread(target=feed_warm, daemon=True).start()
    log.info("Bot ishga tushdi [%s]: @%s | adminlar: %s", VERSION, BOT.get("username"), sorted(ADMIN_IDS) or "YO'Q — botga /admin KOD yozing")
    print("\n>>> AUTO KOREA HUB  versiya %s  (@%s) ishlayapti\n" % (VERSION, BOT.get("username")))
    offset = 0
    while True:
        ups = api("getUpdates", _tries=1, offset=offset, timeout=30, allowed_updates=["message", "callback_query"])
        if ups is None:
            if last_err()[0] == 409:
                log.warning("409: shu token bilan bot BOSHQA joyda ham ishlayapti (boshqa telefon / Termux oynasi / kompyuter). "
                            "Uni to'xtating yoki @BotFather → /revoke bilan yangi token oling.")
                time.sleep(5)
            time.sleep(2)
            continue
        for up in ups:
            offset = up["update_id"] + 1
            pool.submit(handle, up)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("To'xtatildi.")
