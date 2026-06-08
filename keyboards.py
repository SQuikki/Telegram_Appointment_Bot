from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from datetime import datetime, timedelta


def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🧠 Записаться")],
            [KeyboardButton(text="📋 Мои записи")]
        ],
        resize_keyboard=True
    )


def services_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Психолог")],
            [KeyboardButton(text="Консультация")]
        ],
        resize_keyboard=True
    )


def dates_kb():
    today = datetime.now()

    keyboard = []
    row = []

    for i in range(5):
        day = (today + timedelta(days=i)).strftime("%d.%m")
        row.append(KeyboardButton(text=day))

        if len(row) == 2:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )


def time_kb():
    times = ["10:00", "12:00", "14:00", "16:00"]

    keyboard = []
    row = []

    for t in times:
        row.append(KeyboardButton(text=t))

        if len(row) == 2:
            keyboard.append(row)
            row = []

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )