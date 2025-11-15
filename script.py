import asyncio
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F, types
from aiogram.enums.parse_mode import ParseMode
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.client.default import DefaultBotProperties

import gspread
from oauth2client.service_account import ServiceAccountCredentials

# === ТВОЙ ТОКЕН БОТА ===
TOKEN = ""

# === Название Google-таблицы ===
SHEET_NAME = ""

# === Авторизация Google Sheets ===
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]
credentials = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(credentials)
sheet = client.open(SHEET_NAME).sheet1

class Solutions(StatesGroup):
    category = State()
    final = State()

class FAQ(StatesGroup):
    waiting_question = State()


faq_data = {
    "Что такое кастомная автоматизация?": "Это когда всё работает, как ты хочешь.\nА не как “разработчики CRM задумали”.",
    "Зачем мне бот, если есть CRM?": "CRM — это как комбайн, если тебе нужно просто нарезать хлеб.\nА бот — это нож. Быстро. Без кнопок “сегментировать лидов”. 🙃",
    "Сколько это стоит?": "Не “от 499 000 по тарифу космос”.\nСчитаем от задачи. Маленькое — дешево. Большое — по факту.",
    "А это вообще работает?": "Да. Потому что код → логика → результат.\nТут нет места удаче.",
    "Это сложно?": "Если справляешься с телефоном — справишься и с этим.\nВсё покажу. Никто не пострадает.",
    "А вдруг заглючит?": "Тогда я загружу 😎\nСопровождаем. Чиним. Дорабатываем.\n Это не “сайт на Tilda от фрилансера, который пропал”",
    "Сколько делаете по времени?": "MVP — за 3 дня. Посложнее — неделя.\nНо если ты “подумать” будешь 2 недели — сделаю дольше 🙂",
    "Что нужно, чтобы начать?": "Опиши, чем занимаешься.\nОстальное — я. Без Zoom и брифа на 10 страниц.",
    "Хочу спросить что-то другое": "Пиши. Странных вопросов не бывает.\nБывают тупые решения. А у нас — нормальные."
}



# === Состояния ===
class Analysis(StatesGroup):
    wait_ready = State()
    sphere = State()
    channel = State()
    volume = State()
    interest = State()
    extra = State()

# === Кнопки меню ===
main_menu = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="📊 Анализ"), KeyboardButton(text="🛠 Решения")],
    [KeyboardButton(text="💡 Консультация"), KeyboardButton(text="❓ FAQ")],
    [KeyboardButton(text="📩 Контакты")]
], resize_keyboard=True)

# === Базовая настройка бота ===
logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# === /start ===
@dp.message(F.text == "/start")
async def start_cmd(message: Message):
    await message.answer("👋 Добро пожаловать! Выберите интересующий раздел:", reply_markup=main_menu)

# === Начало анализа ===
@dp.message(F.text == "📊 Анализ")
async def start_analysis(message: Message, state: FSMContext):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Поехали")], [KeyboardButton(text="Не сейчас")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await message.answer(
        "👋 Привет! Хочешь понять, что в твоём бизнесе можно автоматизировать, чтобы сэкономить время, нервы и деньги?\n\n"
        "📌 Всего 3 вопроса.\nГотов?",
        reply_markup=kb
    )
    await state.set_state(Analysis.wait_ready)

@dp.message(Analysis.wait_ready)
async def ready_choice(message: Message, state: FSMContext):
    if message.text == "Поехали":
        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="Розничная торговля")],
                [KeyboardButton(text="Услуги (салон, ремонт и т.п.)")],
                [KeyboardButton(text="Онлайн-бизнес / курсы / обучение")],
                [KeyboardButton(text="Доставка / логистика")],
                [KeyboardButton(text="Другое")]
            ],
            resize_keyboard=True, one_time_keyboard=True
        )
        await message.answer("1️⃣ Чем ты занимаешься?", reply_markup=kb)
        await state.set_state(Analysis.sphere)
    else:
        await message.answer("Хорошо! Обращайся, когда будешь готов 🤝", reply_markup=main_menu)
        await state.clear()

@dp.message(Analysis.sphere)
async def step_sphere(message: Message, state: FSMContext):
    await state.update_data(sphere=message.text)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="WhatsApp")],
            [KeyboardButton(text="Instagram / Директ")],
            [KeyboardButton(text="Telegram")],
            [KeyboardButton(text="Google Таблица")],
            [KeyboardButton(text="Excel")],
            [KeyboardButton(text="Везде понемногу 🙃")]
        ],
        resize_keyboard=True, one_time_keyboard=True
    )
    await message.answer("2️⃣ Где сейчас приходят заявки / заказы?", reply_markup=kb)
    await state.set_state(Analysis.channel)

@dp.message(Analysis.channel)
async def step_channel(message: Message, state: FSMContext):
    await state.update_data(channel=message.text)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="До 5")],
            [KeyboardButton(text="5–20")],
            [KeyboardButton(text="20+")],
            [KeyboardButton(text="Не считаю, но устаю каждый день 😅")]
        ],
        resize_keyboard=True, one_time_keyboard=True
    )
    await message.answer("3️⃣ Сколько заявок в день в среднем?", reply_markup=kb)
    await state.set_state(Analysis.volume)

@dp.message(Analysis.volume)
async def step_volume(message: Message, state: FSMContext):
    await state.update_data(volume=message.text)
    data = await state.get_data()

    reply_text = (
        f"📊 Анализ готов!\n\n"
        f"Похоже, ты работаешь в <b>{data['sphere']}</b> и обрабатываешь заявки из <b>{data['channel']}</b>.\n\n"
        f"Уже на этом этапе можно автоматизировать:\n"
        f"– сбор и фиксацию заявок\n"
        f"– уведомления менеджеров\n"
        f"– аналитику и отчёты\n"
        f"– напоминания клиентам\n\n"
        f"⏱ Это может сэкономить тебе от 5 до 15 часов в неделю."
    )

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Да, интересно")], [KeyboardButton(text="Не сейчас")]],
        resize_keyboard=True, one_time_keyboard=True
    )

    await message.answer(reply_text, reply_markup=kb)
    await state.set_state(Analysis.interest)

@dp.message(Analysis.interest)
async def step_interest(message: Message, state: FSMContext):
    if message.text == "Да, интересно":
        await message.answer(
            "✍️ Напиши пару слов:\n– чем именно ты занимаешься\n– где чаще всего теряется время\n– что делаешь вручную\n\n"
            "📤 Или прикрепи скрин, голосовое или таблицу — я сам посмотрю и предложу вариант решения.\n\n"
            "📞 Или хочешь поговорить? Оставь номер — обсудим голосом."
        )
        await state.set_state(Analysis.extra)
    else:
        await message.answer("Понял! Если передумаешь — просто напиши /start 👌", reply_markup=main_menu)
        await state.clear()

@dp.message(Analysis.extra, F.content_type.in_({"text", "voice", "photo", "document", "audio"}))
async def save_and_notify(message: Message, state: FSMContext):
    data = await state.get_data()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    username = message.from_user.username or "не указан"
    admin_id = 1889372535

    # 1. Формируем общий текст заявки
    caption = (
        f"📥 Новая заявка от @{username}:\n\n"
        f"📌 Сфера: {data.get('sphere')}\n"
        f"📲 Канал заявок: {data.get('channel')}\n"
        f"📈 Объём: {data.get('volume')}\n"
    )

    # 2. Подготовим, что записывать в таблицу
    comment_for_table = "—"  # по умолчанию

    # 3. Отправка админу с медиа (если есть)
    if message.voice:
        comment_for_table = "Голосовое сообщение"
        await bot.send_voice(admin_id, voice=message.voice.file_id, caption=caption + "🎤 Голосовое сообщение")
    elif message.photo:
        comment_for_table = "Фото"
        await bot.send_photo(admin_id, photo=message.photo[-1].file_id, caption=caption + "🖼 Фото")
    elif message.document:
        comment_for_table = "Файл"
        await bot.send_document(admin_id, document=message.document.file_id, caption=caption + "📎 Файл")
    elif message.audio:
        comment_for_table = "Аудио"
        await bot.send_audio(admin_id, audio=message.audio.file_id, caption=caption + "🎵 Аудио")
    elif message.text:
        comment_for_table = message.text
        await bot.send_message(admin_id, text=caption + f"🗒 Комментарий:\n{message.text}")

    # 4. Записываем всё в таблицу
    sheet.append_row([
        now,
        username,
        data.get("sphere"),
        data.get("channel"),
        data.get("volume"),
        comment_for_table
    ])

    # 5. Ответ пользователю
    await message.answer("✅ Спасибо! Мы свяжемся с тобой в ближайшее время 🙌", reply_markup=main_menu)
    await state.clear()


@dp.message(F.text == "🛠 Решения")
async def solutions_entry(message: Message, state: FSMContext):
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Розничная торговля")],
            [KeyboardButton(text="Услуги (салон, ремонт и т.п.)")],
            [KeyboardButton(text="Онлайн-школы / обучение")],
            [KeyboardButton(text="Доставка / логистика")],
            [KeyboardButton(text="Производство / склад")],
            [KeyboardButton(text="Другое")]
        ], resize_keyboard=True, one_time_keyboard=True
    )
    await message.answer(
        "Окей, давай подберу тебе готовые решения под твою сферу бизнеса.\nВыбери, куда ты относишься:",
        reply_markup=kb
    )
    await state.set_state(Solutions.category)


@dp.message(Solutions.category)
async def solution_by_category(message: Message, state: FSMContext):
    choice = message.text
    await state.update_data(category=choice)

    if choice == "Розничная торговля":
        text = (
            "🛒 Заявки и заказы\n→ Telegram-бот вместо менеджера. Принимает заказы, сохраняет в таблицу, отправляет уведомления.\n\n"
            "📦 Учёт остатков / аналитика продаж\n→ Google Таблица + бот + панель с автообновлением.\n\n"
            "📣 Рассылки по клиентам\n→ Бот сам делает напоминания, спецпредложения и акции."
        )

    elif choice == "Услуги (салон, ремонт и т.п.)":
        text = (
            "📅 Запись через Telegram\n→ Бот показывает свободные окна, записывает клиента, уведомляет мастера.\n\n"
            "📩 Напоминания клиентам\n→ Автоматически за день до приёма.\n\n"
            "🧾 Учёт услуг и аналитика\n→ Счёт за день, неделя, месяц — по мастерам и услугам."
        )

    elif choice == "Онлайн-школы / обучение":
        text = (
            "📝 Бот-регистратор\n→ Сбор заявок, выдача материалов, проверка оплат.\n\n"
            "📊 Трекинг учеников\n→ Кто открыл уроки, кто прошёл, кто оплатил.\n\n"
            "💌 Напоминания / дожим / автоворонки\n→ Telegram-бот как автоматический менеджер."
        )

    elif choice == "Доставка / логистика":
        text = (
            "📦 Оформление заказов\n→ Telegram-бот с формой, фото, адресом, временем\n\n"
            "📍 Трекинг + уведомления\n→ Бот отправляет статус: “Принят”, “В пути”, “Доставлен”\n\n"
            "🧾 Учёт заказов в таблице / CRM\n→ Автоматическое обновление данных"
        )

    elif choice == "Производство / склад":
        text = (
            "📦 Учёт остатков\n→ Google Таблица + бот для ввода / списания\n\n"
            "⏱ Контроль заказов и поставок\n→ Напоминания, автоматическое расписание, статусы\n\n"
            "📊 Отчётность и аналитика\n→ Дашборд в реальном времени"
        )

    elif choice == "Другое":
        await message.answer("✍️ Напиши пару слов о своём бизнесе — я подберу решение. Можно голосовое или скрин.", reply_markup=main_menu)
        return await state.clear()

    else:
        await message.answer("Выбери, пожалуйста, вариант из списка.")
        return

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔘 Хочу такое")],
            [KeyboardButton(text="🔘 Посмотреть другие сферы")],
            [KeyboardButton(text="🔘 Не знаю, что выбрать — хочу консультацию")]
        ], resize_keyboard=True, one_time_keyboard=True
    )

    await message.answer(f"<b>Вот, что мы можем предложить:</b>\n\n{text}", reply_markup=kb)
    await state.set_state(Solutions.final)


@dp.message(Solutions.final)
async def solution_final(message: Message, state: FSMContext):
    text = message.text.lower()
    username = message.from_user.username or "не указан"
    admin_id = 1889372535

    if "хочу такое" in text:
        await state.update_data(choice="Хочу такое")
        await message.answer("📞 Отлично! Оставь номер или просто напиши 'бот' — и мы свяжемся 🙌")
        return

    if "другие" in text:
        await state.update_data(choice="Посмотреть другие сферы")
        return await solutions_entry(message, state)

    if "консультац" in text:
        await state.update_data(choice="Хочу консультацию")
        await message.answer("✍️ Напиши немного о себе или оставь номер, и мы подскажем!", reply_markup=main_menu)
        return await state.clear()

    # Финальный шаг — пользователь оставляет контакт или комментарий
    if "бот" in text or text.isdigit() or "@" in text or len(text) > 5:
        await state.update_data(contact=text)
        data = await state.get_data()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 📄 Добавляем строку в таблицу
        sheet.append_row([
            now,
            username,
            data.get("category", "—"),
            "—",              # Канал заявок
            "—",              # Кол-во заявок
            data.get("contact", text)
        ])

        # 📩 Отправка тебе
        full_text = (
            f"🛠 <b>Новая заявка по сценарию «Решения»</b>\n\n"
            f"👤 Пользователь: @{username}\n"
            f"📂 Сфера: {data.get('category', '—')}\n"
            f"💡 Выбор: {data.get('choice', '—')}\n"
            f"📞 Контакт или комментарий:\n{data.get('contact', text)}"
        )
        await bot.send_message(admin_id, full_text)

        await message.answer("✅ Спасибо! Мы свяжемся с тобой 🙌", reply_markup=main_menu)
        return await state.clear()

    await message.answer("Ок, если что — я на связи 🙌", reply_markup=main_menu)
    await state.clear()




@dp.message(F.text == "❓ FAQ")
async def faq_start(message: Message, state: FSMContext):
    buttons = [[KeyboardButton(text=q)] for q in faq_data.keys()]
    keyboard = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
    await message.answer("📚 Часто задаваемые вопросы. Нажми на любой из них:", reply_markup=keyboard)
    await state.set_state(FAQ.waiting_question)

@dp.message(FAQ.waiting_question)
async def faq_answer(message: Message, state: FSMContext):
    question = message.text.strip()

    if question in faq_data:
        await message.answer(f"❓ <b>{question}</b>\n\n{faq_data[question]}")
    else:
        await message.answer("Если хочешь — просто напиши свой вопрос или нажми /start чтобы вернуться в меню.")

    # Предлагаем снова выбрать вопрос или завершить
    buttons = [[KeyboardButton(text=q)] for q in faq_data.keys()]
    keyboard = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
    await message.answer("🔁 Хочешь ещё что-то узнать? Выбери следующий вопрос или просто пиши:", reply_markup=keyboard)


@dp.message(F.text == "📩 Контакты")
async def send_contacts(message: Message):
    text = (
        "Как хочешь — так и свяжемся:\n"
        "🔘 <b>Написать в Telegram</b> → <a href='https://t.me/codeflowauto'>@codeflowauto</a>\n"
        "🔘 <b>Написать в WhatsApp</b> → <a href='https://wa.me/77064066319'>+77064066319</a>\n"
        "🔘 <b>Залететь в Instagram</b> → <a href='https://instagram.com/codeflow.studio'>codeflow.studio</a>\n\n"
        "👉 Главное — не откладывай. Мы всё равно решим твою задачу."
    )
    await message.answer(text, disable_web_page_preview=True)


@dp.message(F.text == "💡 Консультация")
async def consult_info(message: Message):
    await message.answer("📊 Просто нажми «Анализ», и мы соберем все данные — это и будет начало консультации 😊")

# === Запуск ===
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
