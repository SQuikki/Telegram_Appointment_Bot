import asyncio

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from config import TOKEN
from keyboards import main_menu, services_kb, dates_kb, time_kb
from states import Booking

from database import (
    add_appointment,
    get_user_appointments,
    delete_appointment,
    is_time_taken,
    get_all_appointments
)

bot = Bot(token=TOKEN)
dp = Dispatcher()

ADMIN_ID = 1023574827


# ================= START =================

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Привет!\nЭто бот записи к специалисту",
        reply_markup=main_menu()
    )


# ================= START BOOKING =================

@dp.message(lambda m: m.text == "🧠 Записаться")
async def start_booking(message: Message, state: FSMContext):
    await message.answer("Выбери услугу:", reply_markup=services_kb())
    await state.set_state(Booking.service)


# ================= SERVICE =================

@dp.message(Booking.service)
async def get_service(message: Message, state: FSMContext):

    if message.text.startswith("/"):
        return

    await state.update_data(service=message.text)

    await message.answer(
        "📅 Выбери дату:",
        reply_markup=dates_kb()
    )

    await state.set_state(Booking.date)


# ================= DATE =================

@dp.message(Booking.date)
async def get_date(message: Message, state: FSMContext):

    if message.text.startswith("/"):
        return

    await state.update_data(date=message.text)

    await message.answer(
        "⏰ Выбери время:",
        reply_markup=time_kb()
    )

    await state.set_state(Booking.time)


# ================= TIME + SAVE =================

@dp.message(Booking.time)
async def get_time(message: Message, state: FSMContext):

    if message.text.startswith("/"):
        return

    data = await state.get_data()

    service = data["service"]
    date = data["date"]
    time = message.text

    # проверка занятости
    if is_time_taken(date, time):
        await message.answer("❌ Это время уже занято, выбери другое")
        return

    add_appointment(
        user_id=message.from_user.id,
        service=service,
        date=date,
        time=time
    )

    await message.answer(
        "✅ Запись создана!\n\n"
        f"🧠 Услуга: {service}\n"
        f"📅 Дата: {date}\n"
        f"⏰ Время: {time}",
        reply_markup=main_menu()
    )

    await state.clear()


# ================= MY APPOINTMENTS =================

@dp.message(lambda m: m.text == "📋 Мои записи")
async def my_appointments(message: Message):

    rows = get_user_appointments(message.from_user.id)

    if not rows:
        await message.answer("📭 У тебя пока нет записей")
        return

    text = "📋 Твои записи:\n\n"

    for appt_id, service, date, time in rows:
        text += (
            f"🆔 {appt_id}\n"
            f"🧠 {service}\n"
            f"📅 {date} {time}\n\n"
        )

    text += "❌ Отменить запись: /cancel ID"

    await message.answer(text)


# ================= CANCEL =================

@dp.message(Command("cancel"))
async def cancel(message: Message):

    parts = message.text.split()

    if len(parts) < 2:
        await message.answer("Напиши: /cancel ID")
        return

    try:
        appt_id = int(parts[1])
    except:
        await message.answer("❌ ID должен быть числом")
        return

    delete_appointment(appt_id, message.from_user.id)

    await message.answer("❌ Запись отменена")

# ================= ADMIN =================

@dp.message(Command("admin"))
async def admin_panel(message: Message):

    if message.from_user.id != ADMIN_ID:
        await message.answer("⛔ Нет доступа")
        return

    await message.answer(
        "👑 Админ-панель\n\n"
        "/all - все записи\n"
        "/stats - статистика"
    )


@dp.message(Command("all"))
async def all_records(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    rows = get_all_appointments()

    if not rows:
        await message.answer("Записей нет")
        return

    text = "📋 Все записи:\n\n"

    for appt_id, user_id, service, date, time in rows:
        text += (
            f"🆔 {appt_id}\n"
            f"👤 {user_id}\n"
            f"🧠 {service}\n"
            f"📅 {date} {time}\n\n"
        )

    await message.answer(text)


@dp.message(Command("stats"))
async def stats(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    rows = get_all_appointments()

    await message.answer(
        f"📊 Всего записей: {len(rows)}"
    )


# ================= RUN =================

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())