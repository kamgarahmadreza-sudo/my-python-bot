import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram.client.session.aiohttp import AiohttpSession
from sympy import sympify

# توکن را از متغیر محیطی بخوان
TOKEN = os.getenv("BOT_TOKEN", "8998388269:AAGW30XGr-6cKBvb0vPS73uDk03fsZw2a3Q")

logging.basicConfig(level=logging.INFO)

# پروکسی SOCKS5
proxy_url = "socks5://127.0.0.1:1080"
session = AiohttpSession(proxy=proxy_url)

bot = Bot(token=TOKEN, session=session)
dp = Dispatcher()

user_data = {}

def stylish_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧹 C", callback_data="C"),
            InlineKeyboardButton(text="(", callback_data="("),
            InlineKeyboardButton(text=")", callback_data=")"),
            InlineKeyboardButton(text="⌫", callback_data="DEL"),
        ],
        [
            InlineKeyboardButton(text="7️⃣", callback_data="7"),
            InlineKeyboardButton(text="8️⃣", callback_data="8"),
            InlineKeyboardButton(text="9️⃣", callback_data="9"),
            InlineKeyboardButton(text="➗", callback_data="÷"),
        ],
        [
            InlineKeyboardButton(text="4️⃣", callback_data="4"),
            InlineKeyboardButton(text="5️⃣", callback_data="5"),
            InlineKeyboardButton(text="6️⃣", callback_data="6"),
            InlineKeyboardButton(text="✖️", callback_data="×"),
        ],
        [
            InlineKeyboardButton(text="1️⃣", callback_data="1"),
            InlineKeyboardButton(text="2️⃣", callback_data="2"),
            InlineKeyboardButton(text="3️⃣", callback_data="3"),
            InlineKeyboardButton(text="➖", callback_data="-"),
        ],
        [
            InlineKeyboardButton(text="0️⃣", callback_data="0"),
            InlineKeyboardButton(text=".", callback_data="."),
            InlineKeyboardButton(text="=", callback_data="="),
            InlineKeyboardButton(text="➕", callback_data="+"),
        ],
        [
            InlineKeyboardButton(text="√", callback_data="sqrt("),
            InlineKeyboardButton(text="%", callback_data="%"),
            InlineKeyboardButton(text="π", callback_data="pi"),
            InlineKeyboardButton(text="📜", callback_data="HISTORY"),
        ]
    ])
    return keyboard

def display(user_id):
    expr = user_data.get(user_id, {}).get("expression", "")
    return f"""
╔══════════════════╗
║   🧮 𝑷𝑹𝑬𝑴𝑰𝑼𝑴 𝑪𝑨𝑳𝑪 ║
╠══════════════════╣
║  💻 {expr if expr else '0'}
╚══════════════════╝
"""

@dp.message(Command("start"))
async def start(message: types.Message):
    user_id = message.from_user.id
    user_data[user_id] = {
        "expression": "",
        "history": []
    }
    await message.answer(
        display(user_id),
        reply_markup=stylish_keyboard()
    )

@dp.callback_query()
async def handle_buttons(callback: types.CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in user_data:
        user_data[user_id] = {"expression": "", "history": []}

    current_expression = user_data[user_id]["expression"]
    data = callback.data

    if data == "C":
        new_expression = ""

    elif data == "DEL":
        new_expression = current_expression[:-1]

    elif data == "=":
        try:
            formatted_expr = current_expression.replace("×", "*").replace("÷", "/").replace("%", "/100")
            result = sympify(formatted_expr).evalf()
            user_data[user_id]["history"].append(f"{current_expression} = {result}")
            new_expression = str(result)
        except Exception as e:
            logging.error(f"Calculation error for user {user_id}: {e}")
            new_expression = "❌ Error"

    elif data == "HISTORY":
        history_items = user_data[user_id]["history"]
        history_display = "\n".join(history_items[-5:]) if history_items else "📭 تاریخچه خالی است"
        await callback.message.answer(f"📜 آخرین محاسبات:\n\n{history_display}")
        await callback.answer()
        return

    elif data == "sqrt(":
        new_expression = current_expression + "sqrt("

    elif data == "pi":
        new_expression = current_expression + "pi"

    elif data == "%":
        new_expression = current_expression + "%"

    else:
        new_expression = current_expression + data

    user_data[user_id]["expression"] = new_expression

    await callback.message.edit_text(
        display(user_id),
        reply_markup=stylish_keyboard()
    )

    await callback.answer()

async def main():
    print("✅ Bot is connected and starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
