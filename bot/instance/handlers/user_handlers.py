from aiogram import Router, F, types
from aiogram.types import  InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from asgiref.sync import sync_to_async
import asyncio
import re
from decouple import config

from bot.models import  QuestionOption, UserApplication, UserAnswer, Doctor
from .conf import BOT
from .bottens import phone_button, get_directions_keyboard
from .messages import (
    WELCOME_TEXT, NO_DIRECTIONS_TEXT, INVALID_CHOICE_TEXT,
    ASK_FULLNAME_TEXT, APPLICATION_NOT_FOUND_TEXT, ASK_AGE_TEXT,
    ASK_REGION_TEXT, APPLICATION_ACCEPTED_TEXT, APPLICATION_ACCEPTED_TEXT1
)
from .utils import (
    FULLNAME_ERROR, PHONE_ERROR, ask_phone_message,
    validate_full_name, normalize_phone, send_group_message_bg,
    get_doctors, get_user, create_user, save_user,
    get_direction_by_title, get_question, get_question_options,
    save_user_answer, can_apply_direction, create_application,
    get_last_application, get_user_application,send_direction_post_if_exists
)

AGE_REGEX = re.compile(r"^[1-9][0-9]?$|^1[01][0-9]$|^100$")
user_router = Router()

GROUP_CHAT_ID = int(config("GROUP_CHAT_ID"))


# ================= FSM =================
class SurveyFSM(StatesGroup):
    direction = State()
    answering = State()

class UserInfoFSM(StatesGroup):
    additional = State()
    full_name = State()
    age = State()
    region = State()
    phone = State()


# ================= START =================
@user_router.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    await state.clear()
    user = await get_user(message.from_user.id)
    if not user:
        user = await create_user(message.from_user.id)

    await sync_to_async(UserApplication.objects.filter(user=user, is_finished=False).delete)()
    kb = await get_directions_keyboard()

    if kb is None:
        await message.answer(text=NO_DIRECTIONS_TEXT, parse_mode="HTML")
        return

    await message.answer(text=WELCOME_TEXT, reply_markup=kb, parse_mode="HTML")
    await state.set_state(SurveyFSM.direction)


# ================= DIRECTION =================
@user_router.message(F.text.startswith("➡️ "))
async def direction_handler(message: types.Message, state: FSMContext):
    direction_title = message.text.replace("➡️", "").strip()
    direction = await get_direction_by_title(direction_title)
    if not direction:
        await message.answer(text=INVALID_CHOICE_TEXT, parse_mode="HTML")
        return

    user = await get_user(message.from_user.id)
    can_apply = await can_apply_direction(user=user, direction=direction)
    if not can_apply:
        await message.answer("Siz bu yo‘nalishga allaqachon ariza topshirgansiz ✅")
        return

    application = await create_application(user, direction)
    application.current_question_order = 1
    await sync_to_async(application.save)()
    await state.set_state(SurveyFSM.answering)
    await send_question(message, application, state)


# ================= QUESTIONS =================
async def send_question(message: types.Message, application: UserApplication, state: FSMContext):
    question = await get_question(application)
    if not question:
        await state.set_state(UserInfoFSM.additional)
        await message.answer(text="❓💬 Qo‘shimcha savolingiz bo‘lsa kiriting, agar yo‘q bo‘lsa ‘yo‘q’ deb yozing", parse_mode="HTML")
        return "done"

    options = await get_question_options(question)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=o.text, callback_data=f"ans:{o.id}")] for o in options]
    )
    await message.answer(f"{question.text} ❓", reply_markup=kb, parse_mode="HTML")
    return "sent"


# ================= ANSWER HANDLER =================
@user_router.callback_query(SurveyFSM.answering, F.data.startswith("ans:"))
async def answer_handler(callback: CallbackQuery, state: FSMContext):
    # Instant feedback
    await callback.answer("✅ Javob qabul qilindi!", show_alert=False)

    user = await get_user(callback.from_user.id)
    application = await get_last_application(user)
    if not application:
        await callback.message.answer(text=APPLICATION_NOT_FOUND_TEXT, parse_mode="HTML")
        return

    question = await get_question(application)
    if not question:
        await state.set_state(UserInfoFSM.additional)
        await callback.message.answer(text="❓💬 Qo‘shimcha savolingiz bo‘lsa kiriting, agar yo‘q bo‘lsa ‘yo‘q’ deb yozing", parse_mode="HTML")
        return

    option_id = int(callback.data.split(":")[1])
    option = await sync_to_async(QuestionOption.objects.get)(id=option_id)

    # Delete old answer & save new one
    await sync_to_async(application.answers.filter(question=question).delete)()
    await save_user_answer(application, question, option)

    application.current_question_order += 1
    await sync_to_async(application.save)()
    await send_question(callback.message, application, state)


# ================= USER INFO =================
@user_router.message(UserInfoFSM.additional)
async def additional_handler(message: types.Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    user.additional = message.text.strip()
    await save_user(user)
    await state.set_state(UserInfoFSM.full_name)
    await message.answer(text=ASK_FULLNAME_TEXT, parse_mode="HTML")



@user_router.message(UserInfoFSM.full_name)
async def full_name_handler(message: types.Message, state: FSMContext):
    if not await validate_full_name(message.text):
        await message.answer(FULLNAME_ERROR, parse_mode="HTML")
        return

    user = await get_user(message.from_user.id)
    user.full_name = message.text.strip()
    await save_user(user)
    await state.set_state(UserInfoFSM.age)
    await message.answer(text=ASK_AGE_TEXT, parse_mode="HTML")



@user_router.message(UserInfoFSM.age)
async def age_handler(message: types.Message, state: FSMContext):
    text = message.text.strip()
    if not AGE_REGEX.match(text):
        await message.answer("❌ Iltimos, 1 dan 100 gacha bo‘lgan musbat son kiriting.")
        return

    age = int(text)
    user = await get_user(message.from_user.id)
    user.age = age
    await save_user(user)
    await state.set_state(UserInfoFSM.region)
    await message.answer(ASK_REGION_TEXT, parse_mode="HTML")



@user_router.message(UserInfoFSM.region)
async def region_handler(message: types.Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    user.region = message.text.strip()
    await save_user(user)
    await state.set_state(UserInfoFSM.phone)
    await phone_button(message, ask_phone_message)



@user_router.message(UserInfoFSM.phone)
async def phone_handler(message: types.Message, state: FSMContext):
    phone = message.contact.phone_number if message.contact else message.text
    normalized = await normalize_phone(phone)
    if not normalized:
        await message.answer(PHONE_ERROR)
        return

    user = await get_user(message.from_user.id)
    user.phone = normalized
    await save_user(user)

    # Application olish
    application = await get_user_application(user, direction=None)
    if not application:
        await message.answer(text=APPLICATION_NOT_FOUND_TEXT, parse_mode="HTML")
        return

    # User answers
    answers = await sync_to_async(list)(
        UserAnswer.objects.filter(application=application)
        .select_related("question", "option")
    )
    user_answers = [{"question": a.question.text, "answer": a.option.text} for a in answers]

    # Directionni async chaqirish
    direction_obj = await sync_to_async(lambda: application.direction)()
    direction_text = direction_obj.title

    # Groupga yuborish va Sheets
    asyncio.create_task(send_group_message_bg(
        bot=BOT,
        group_chat_id=GROUP_CHAT_ID,
        username=message.from_user.username,
        full_name=user.full_name,
        additional=user.additional,
        age=user.age,
        region=user.region,
        phone=user.phone,
        user_answers=user_answers,
        direction_text=direction_text,
        chat_id=message.from_user.id
    ))

    # Application tugatish
    application.is_finished = True
    await sync_to_async(application.save)()

    # Userga xabar
    await message.answer(text=APPLICATION_ACCEPTED_TEXT1, parse_mode="HTML")

    # Doctorsni yuborish
    await send_doctors(message, direction_obj)

    # Direction postlarini yuborish (text, video, image)
    await send_direction_post_if_exists(message, direction_obj)
    await state.clear()





# ================= DOCTORS =================
async def send_doctors(message: types.Message, direction):
    def _get_doctors():
        return list(Doctor.objects.filter(direction=direction).select_related("direction"))
    doctors = await sync_to_async(_get_doctors)()
    kb = await get_directions_keyboard()
    if not doctors:
        await message.answer(text=APPLICATION_ACCEPTED_TEXT,parse_mode="HTML",disable_web_page_preview=True,reply_markup=kb)
        return

    for d in doctors:
        text = (
            f"👨‍⚕️ <b>{d.name}</b>\n"
            "-------------------------------------\n"
            f"🩺 Yo‘nalish: <i>{d.direction.title}</i>\n"
            f"🏥 Klinikasi: <b>MADERNA</b>\n"
            f"📞 Telefon: {d.phone or 'Mavjud emas'}\n"
            "--------------------------------------\n"
            f"{d.bio}"
        )
        await message.answer(text, reply_markup=kb, parse_mode="HTML")
