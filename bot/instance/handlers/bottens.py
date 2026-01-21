from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from asgiref.sync import sync_to_async
from bot.models import MedDirection

async def get_directions_keyboard():
  
    directions = await sync_to_async(list)(MedDirection.objects.all())
    if not directions:
        return None  
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=f"➡️ {d.title}")] for d in directions],
        resize_keyboard=True
    )
    return kb


async def phone_button(message: Message, text: str):
    """Telefon raqam yuborish tugmasi"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📲 Raqam jo'natish", request_contact=True)]],
        resize_keyboard=True
    )
    await message.answer(text=text, reply_markup=keyboard, parse_mode='HTML')



async def face_button_for_admin(message: Message, text: str):
  keyboard = ReplyKeyboardMarkup(
        keyboard=[
           [KeyboardButton(text="Xabar Yuborish 📝"),KeyboardButton(text="Jonli Efirni Bo'shlash 📺")]
            ],
        resize_keyboard=True
    )
  await message.answer(text=text, reply_markup=keyboard, parse_mode='HTML')


def subscribe_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="📢 Kanalga a’zo bo‘ling", url="https://t.me/testchennelforbotkonkur")
    kb.button(text="✅ A’zo bo‘ldim", callback_data="added")
    kb.adjust(1)
    return kb.as_markup()



async def face_btn(message: Message, text: str):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📃So‘rov qoldirish"),KeyboardButton(text="✅Foydali Maslahatlar")]],
        resize_keyboard=True)

    await message.answer(text=text, reply_markup=keyboard, parse_mode='HTML')
