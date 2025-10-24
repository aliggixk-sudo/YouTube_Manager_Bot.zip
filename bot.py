from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.utils import executor
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from backend.database import SessionLocal
from backend.models import Subscriber, Channel
from backend.auto_publish import publish_for_all_channels
import threading, time, random, string, os
from datetime import datetime, timedelta

BOT_TOKEN = 7974735297:AAG29-LudL3GxO5GlWTTsG0sbxePVwpEs94
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot, storage=MemoryStorage())

ADMIN_IDS = [8450811897]

class States(StatesGroup):
    waiting_for_credentials = State()
    waiting_for_channel = State()

start_buttons = InlineKeyboardMarkup()
start_buttons.add(InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login"))
start_buttons.add(InlineKeyboardButton("💳 تفعيل الاشتراك", callback_data="subscribe"))

user_buttons = InlineKeyboardMarkup()
user_buttons.add(InlineKeyboardButton("🔗 ربط القناة", callback_data="link_channel"))
user_buttons.add(InlineKeyboardButton("📊 متابعة الاشتراك", callback_data="check_status"))

admin_buttons = InlineKeyboardMarkup()
admin_buttons.add(InlineKeyboardButton("➕ إضافة مشترك", callback_data="add_subscriber"))
admin_buttons.add(InlineKeyboardButton("✏️ تعديل اشتراك", callback_data="update_subscriber"))
admin_buttons.add(InlineKeyboardButton("🗑 حذف مشترك", callback_data="delete_subscriber"))

def generate_username(): return "user"+''.join(random.choices(string.digits, k=4))
def generate_password(): return ''.join(random.choices(string.ascii_letters+string.digits, k=6))
def is_admin(user_id): return user_id in ADMIN_IDS

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    if is_admin(message.from_user.id):
        await message.reply("لوحة الإدارة:", reply_markup=admin_buttons)
    else:
        await message.reply("اختر خيارك:", reply_markup=start_buttons)

@dp.callback_query_handler(lambda c: c.data)
async def callbacks(call: types.CallbackQuery):
    db = SessionLocal()
    user_id = call.from_user.id
    if call.data == "login":
        await bot.send_message(user_id, "أرسل يوزر وباسورد بهذا الشكل: username,password")
        await States.waiting_for_credentials.set()
    elif call.data == "subscribe":
        if is_admin(user_id):
            username, password = generate_username(), generate_password()
            new_sub = Subscriber(
                telegram_id=user_id,
                username=username,
                password=password,
                plan="Pro",
                max_channels=3,
                channels_added=0,
                subscription_end=datetime.now()+timedelta(days=30),
                payment_status="confirmed"
            )
            db.add(new_sub)
            db.commit()
            await bot.send_message(user_id, f"تم تفعيل الاشتراك!\nيوزر: {username}\nباسورد: {password}")
        else:
            await bot.send_message(user_id, "❌ ليس لديك صلاحية")
    elif call.data == "link_channel":
        await bot.send_message(user_id, "أرسل رابط القناة أو ID القناة:")
        await States.waiting_for_channel.set()
    db.close()

@dp.message_handler(state=States.waiting_for_credentials)
async def login_user(message: types.Message, state: FSMContext):
    try:
        username, password = message.text.split(",")
    except:
        await message.reply("❌ الصيغة خاطئة: username,password")
        return
    db = SessionLocal()
    user = db.query(Subscriber).filter(Subscriber.username==username).first()
    if not user or user.password != password:
        await message.reply("❌ بيانات غير صحيحة")
        db.close()
        return
    if user.telegram_id != message.from_user.id:
        await message.reply("❌ لا يمكنك استخدام هذا الحساب من حساب آخر")
        db.close()
        return
    if user.subscription_end < datetime.now():
        await message.reply("❌ انتهت مدة الاشتراك")
        db.close