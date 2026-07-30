import os
import threading

from flask import Flask
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)


# =========================
# CẤU HÌNH
# =========================

TOKEN = os.getenv("BOT_TOKEN")

LINKS = {
    "👥 CỘNG ĐỒNG TELEGRAM": "https://t.me/million_vnchat",
    "📢 CHANNEL TELEGRAM": "https://t.me/Million_VN",
    "🌐 WEBSITE CHÍNH THỨC": "https://www.million.com/vi-vn",
    "📚 BÍ QUYẾT GIAO DỊCH": "https://t.me/MilionNews",
}

KEYBOARD = [
    ["👥 CỘNG ĐỒNG TELEGRAM", "📢 CHANNEL TELEGRAM"],
    ["🌐 WEBSITE CHÍNH THỨC", "📚 BÍ QUYẾT GIAO DỊCH"],
]


# =========================
# WEB SERVER CHO BACK4APP
# =========================

web_app = Flask(name)


@web_app.route("/")
def home():
    return "Million Telegram Bot is running", 200


@web_app.route("/health")
def health():
    return {"status": "healthy"}, 200


def run_web_server():
    port = int(os.environ.get("PORT", 8080))

    web_app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
        use_reloader=False,
    )


# =========================
# TELEGRAM BOT
# =========================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    keyboard = ReplyKeyboardMarkup(
        KEYBOARD,
        resize_keyboard=True,
        is_persistent=True,
        one_time_keyboard=False,
        input_field_placeholder="Vui lòng chọn một mục...",
    )

    await update.message.reply_text(
        "Chào mừng bạn đến với Million! 🚀\n\n"
        "Vui lòng chọn một mục bên dưới:",
        reply_markup=keyboard,
    )


async def handle_button(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    button = update.message.text

    if button in LINKS:
        await update.message.reply_text(
            f"🔗 Truy cập tại đây:\n{LINKS[button]}",
            disable_web_page_preview=True,
        )
    else:
        await update.message.reply_text(
            "Vui lòng chọn một trong các mục trên bàn phím."
        )


def main():
    if not TOKEN:
        raise ValueError(
            "Chưa thiết lập biến môi trường BOT_TOKEN trên Back4app"
        )

    # Mở cổng 8080 để Back4app kiểm tra sức khỏe container
    web_thread = threading.Thread(
        target=run_web_server,
        daemon=True,
    )
    web_thread.start()

    # Khởi tạo Telegram bot
    telegram_app = Application.builder().token(TOKEN).build()

    telegram_app.add_handler(
        CommandHandler("start", start)
    )

    telegram_app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_button,
        )
    )

    print("Million Telegram Bot đang hoạt động...")

    telegram_app.run_polling(
        drop_pending_updates=True
    )


if name == "main":
    main()
