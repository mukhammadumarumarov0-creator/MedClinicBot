import re
from asgiref.sync import sync_to_async
from aiogram import Bot
from bot.models import User, MedDirection, UserApplication, Question, QuestionOption, UserAnswer, Doctor
from .service import write_user_and_answers_bg
from decouple import config 
from bot.models import MedDirection,DirectionPost
from aiogram.types import Message
from aiogram.exceptions import TelegramBadRequest
import asyncio

MAX_CAPTION_LENGTH = 1024




ask_phone_message = (
    "<b>📲 Telefon raqamingizni kiriting yoki pastdagi 📞 tugmani bosing</b>"
)

FULLNAME_ERROR = (
    "❌ Iltimos, Ism va Familiyangizni to‘liq va to‘g‘ri kiriting.\n"
    "Masalan: Muhammad Umarov\n\n"
    "👉 Faqat harflardan foydalaning."
)

PHONE_ERROR = (
    "❌ Telefon raqam noto‘g‘ri.\n"
    "📱 Namuna: +998901234567\n"
    "Yoki pastdagi 📞 tugmani bosing."
)





@sync_to_async
def get_doctors(direction: MedDirection):
    return list(Doctor.objects.filter(direction=direction))

async def validate_full_name(full_name: str) -> bool:
    regex = (
        r"^[A-Za-zА-Яа-яЎўҚқҒғҲҳЁё]+"
        r"(?:['’][A-Za-zА-Яа-яЎўҚқҒғҲҳЁё]+)?"
        r"\s"
        r"[A-Za-zА-Яа-яЎўҚқҒғҲҳЁё]+"
        r"(?:['’][A-Za-zА-Яа-яЎўҚқҒғҲҳЁё]+)?$"
    )
    return bool(re.fullmatch(regex, full_name.strip()))

async def normalize_phone(phone: str) -> str | None:
    phone_regex = r"^\+998(90|91|93|94|95|97|98|99|33|88)\d{7}$"
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("998") and len(digits) == 12:
        digits = "+" + digits
    elif len(digits) == 9:
        digits = "+998" + digits
    else:
        return None
    return digits if re.fullmatch(phone_regex, digits) else None

async def get_user_data(user: User):
    application = await sync_to_async(lambda: UserApplication.objects.filter(user=user).first())()
    if not application:
        return None
    answers_qs = application.answers.select_related("question", "option")
    answers = await sync_to_async(list)(answers_qs)
    return {
        "chat_id": user.chat_id,
        "full_name": user.full_name,
        "age": user.age,
        "region": user.region,
        "phone": user.phone,
        "telegram_username": user.username,
        "direction": application.direction.title if application else None,
        "answers": [{"question": a.question.text, "answer": a.option.text} for a in answers]
    }

async def send_group_message_bg(
    bot: Bot,
    username: str,
    additional: str,
    full_name: str,
    age: int,
    region: str,
    phone: str,
    user_answers: list,
    direction_text: str,
    group_chat_id: int,
    chat_id=None,
):
    """
    Foydalanuvchi ma'lumotlarini Telegram groupga yuboradi
    va Google Sheetsga yozadi.
    """
    try:
        # Foydalanuvchi info text
        user_info = (
            f"👤 Foydalanuvchi: {full_name}\n"
            f"🎂 Yosh: {age}\n"
            f"🏙 Viloyat: {region}\n"
            f"📞 Telefon: {phone}\n"
            f"💬 Telegram: @{username if username else 'Yo‘q'}\n"
            f"✳️ Qo‘shimcha: {additional}"
        )

        # Javoblar text
        answers_text = "\n".join(
            f"❓ {a['question']}\n➡️ {a['answer']}" for a in user_answers
        ) or "Javoblar mavjud emas"

        # Telegram text
        text = (
            f"<b>🩺 Yo‘nalish: {direction_text}</b>\n\n"
            f"{user_info}\n\n"
            f"<b>📋 Savollar va javoblar:</b>\n{answers_text}"
        )

        # Telegram groupga yuborish
        await bot.send_message(group_chat_id, text, parse_mode="HTML")

        # Google Sheetsga yozish
        await write_user_and_answers_bg(
            chat_id=chat_id,
            full_name=full_name,
            age=age,
            region=region,
            phone=phone,
            telegram_username=username,
            direction=direction_text,
            user_answers=user_answers
        )

        print("✅ Groupga yuborildi va Sheetsga yozildi")

    except Exception as e:
        print("❌ Group yoki Sheetsga yuborishda xatolik:", repr(e))




@sync_to_async
def get_user(chat_id: int):
    return User.objects.filter(chat_id=chat_id).first()

@sync_to_async
def create_user(chat_id: int):
    return User.objects.create(chat_id=chat_id)

@sync_to_async
def save_user(user: User):
    user.save()
    return user

@sync_to_async
def get_direction_by_title(title: str):
    return MedDirection.objects.filter(title=title).first()

@sync_to_async
def get_question(application: UserApplication):
    return Question.objects.filter(
        direction=application.direction,
        order=application.current_question_order
    ).first()

@sync_to_async
def get_question_options(question: Question):
    return list(question.options.all())

@sync_to_async
def save_user_answer(application: UserApplication, question: Question, option: QuestionOption):
    return UserAnswer.objects.create(
        application=application,
        question=question,
        option=option
    )

@sync_to_async
def can_apply_direction(user: User, direction: MedDirection) -> bool:
    # Faqat tugallangan applicationlarni tekshiradi
    return not UserApplication.objects.filter(
        user=user,
        direction=direction,
        is_finished=True
    ).exists()

@sync_to_async
def create_application(user: User, direction: MedDirection):
    # Agar ariza allaqachon mavjud bo'lsa, mavjudini qaytarish
    app, created = UserApplication.objects.get_or_create(
        user=user,
        direction=direction,
        defaults={"current_question_order": 1, "is_finished": False}
    )
    return app


@sync_to_async
def get_last_application(user: User):
    return UserApplication.objects.filter(user=user, is_finished=False).last()

@sync_to_async
def get_user_application(user: User, direction: MedDirection = None):
    """
    Foydalanuvchining tugallanmagan arizasini olish.
    Agar direction berilsa, shuni tekshiradi,
    agar direction None bo'lsa, oxirgi tugallanmagan arizani oladi.
    """
    if direction:
        return UserApplication.objects.filter(user=user, direction=direction, is_finished=False).last()
    return UserApplication.objects.filter(user=user, is_finished=False).last()


async def send_direction_post_if_exists(message: Message, direction):
    # Barcha postlarni olish
    posts = await sync_to_async(lambda: list(direction.posts.order_by("id")))()

    for post in posts:
        try:
            caption = post.text if post.text else None
            if caption and len(caption) > MAX_CAPTION_LENGTH:
                caption = caption[:MAX_CAPTION_LENGTH]  # kesib olamiz

            if post.img_url:
                # Rasm bo'lsa, caption bilan yuboramiz
                await message.answer_photo(photo=post.img_url,caption=caption,parse_mode="HTML")
            elif post.video_url:
                # Video bo'lsa, caption bilan yuboramiz
                await message.answer_video(video=post.video_url,caption=caption,parse_mode="HTML")
            elif caption:
                # Faqat text bo'lsa
                await message.answer(text=caption, parse_mode="HTML")
            # Agar hech nima bo'lmasa, o'tib ketadi
        except TelegramBadRequest as e:
            # Telegram xatoliklarini log qilamiz, post ketishda to'xtamaydi
            print(f"❌ Post yuborishda xatolik: {e}")
        except Exception as e:
            # Boshqa xatolar ham tutiladi
            print(f"❌ Noma'lum xatolik: {e}")

        # Keyingi postdan oldin 2 soniya kutish
        await asyncio.sleep(2)
    




# ADDRESS_RE = re.compile(r"^[A-Za-zʻʼ’‘-]+(?:\s[A-Za-zʻʼ’‘-]+)*(?:,\s*[A-Za-zʻʼ’‘-]+(?:\s[A-Za-zʻʼ’‘-]+)*)*$")

# def validate_address(text: str) -> bool:
#     text = text.strip()
#     if not (5 <= len(text) <= 100):
#         return False
#     return bool(ADDRESS_RE.match(text))