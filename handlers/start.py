from aiogram import Router, F, types
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from states import DocUploadFlow
from utils.keyboards import get_document_type_keyboard

router = Router()

@router.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext) -> None:
    current_state = await state.get_state()
    if current_state is None:
        await message.answer("There is nothing active to cancel.")
        return

    # Wipe the existing memory cache explicitly
    await state.clear()
    await message.answer(
        "🚫 <b>Action Cancelled</b>\n\nAll your temporary progression has been completely cleared. "
        "Type /start to begin a new registration whenever you are ready.",
        parse_mode="HTML"
    )

@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext) -> None:
    # Clear any previous state
    await state.clear()
    
    # Store native Telegram identity details
    await state.update_data(
        telegram_id=message.from_user.id,
        telegram_username=message.from_user.username or "None"
    )
    
    # Set the state to wait for phone first
    await state.set_state(DocUploadFlow.waiting_for_phone)
    
    welcome_text = (
        "👋 <b>Welcome!</b> This bot will securely extract your details and help you register.\n\n"
        "📱 First, please enter your <b>phone number</b> (e.g., +998...):"
    )
    
    await message.answer(welcome_text, parse_mode="HTML")

@router.message(DocUploadFlow.waiting_for_phone, F.text)
async def process_phone(message: types.Message, state: FSMContext) -> None:
    phone = message.text.strip().replace(" ", "")
    
    # Strict Uzbek phone validator (+998 followed by exactly 9 digits)
    if not (phone.startswith("+998") and len(phone) == 13 and phone[1:].isdigit()):
        await message.answer(
            "⚠️ <b>Invalid phone number.</b>\nIt must start with +998 and contain exactly 12 digits (e.g., +998901234567).\n"
            "Please try again:",
            parse_mode="HTML"
        )
        return

    await state.update_data(phone_number=phone)
    await state.set_state(DocUploadFlow.waiting_for_email)
    await message.answer("📧 Thank you! Now, please enter your <b>email address</b>:", parse_mode="HTML")

@router.message(DocUploadFlow.waiting_for_email, F.text)
async def process_email(message: types.Message, state: FSMContext) -> None:
    email = message.text.strip()
    
    # Simple email integrity
    if "@" not in email:
        await message.answer(
            "⚠️ <b>Invalid email address.</b>\nIt must contain an '@' symbol. Please try again:",
            parse_mode="HTML"
        )
        return
        
    await state.update_data(email=email)
    await state.set_state(DocUploadFlow.choosing_document_type)
    await message.answer(
        "📝 Perfect! Now please select the type of document you are going to upload:",
        reply_markup=get_document_type_keyboard()
    )
