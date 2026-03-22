import uuid
from datetime import datetime

from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import InputMediaPhoto

from states import ReviewFlow
from utils.keyboards import get_review_keyboard
from config import ADMIN_CHAT_ID

router = Router()

def build_summary_text(data: dict) -> str:
    """Helper method to strictly format the normalized fields for the candidate view."""
    return f"""
📝 <b>Please review your extracted information:</b>

📧 <b>Email:</b> {data.get('email', 'Missing')}
📱 <b>Phone Number:</b> {data.get('phone_number', 'Missing')}
📄 <b>Document Type:</b> {data.get('doc_type', 'Unknown')}
👤 <b>First Name:</b> {data.get('first_name', 'Missing')}
👤 <b>Last Name:</b> {data.get('last_name', 'Missing')}
🛂 <b>Document Number:</b> {data.get('passport_or_document_number', 'Missing')}
📆 <b>Date of Birth:</b> {data.get('date_of_birth', 'Missing')}
⏳ <b>Expiry Date:</b> {data.get('expiry_date', 'Missing')}
⚧ <b>Sex:</b> {data.get('sex', 'Missing')}
🌍 <b>Nationality:</b> {data.get('nationality', 'Missing')}
🆔 <b>Personal Number:</b> {data.get('personal_number', 'Missing')}

<i>If anything is incorrect or marked as missing, please use the Edit buttons below to correct the value manually.</i>
"""

@router.callback_query(ReviewFlow.reviewing_data, F.data.startswith("edit_"))
async def process_edit_button(callback: types.CallbackQuery, state: FSMContext):
    # Isolate which strict field the user intends to overwrite
    field_to_edit = callback.data.replace("edit_", "")
    
    await state.update_data(current_edit_field=field_to_edit)
    
    await callback.message.edit_text(
        f"✏️ Please type the correct value for <b>{field_to_edit}</b>:",
        parse_mode="HTML"
    )
    await state.set_state(ReviewFlow.editing_field)
    await callback.answer()

@router.message(ReviewFlow.editing_field, F.text)
async def process_new_field_value(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    field = user_data.get("current_edit_field")
    new_value = message.text.strip()
    
    # Enforce editing validation rules for critical fields
    if field == "phone_number":
        phone = new_value.replace(" ", "")
        if not (phone.startswith("+998") and len(phone) == 13 and phone[1:].isdigit()):
            await message.answer(
                "⚠️ <b>Invalid phone number.</b>\nIt must start with +998 and contain exactly 12 digits (e.g., +998901234567).\n"
                "Please type a valid phone number:",
                parse_mode="HTML"
            )
            return
        new_value = phone

    elif field == "email":
        if "@" not in new_value:
            await message.answer(
                "⚠️ <b>Invalid email address.</b>\nIt must contain an '@' symbol.\n"
                "Please type a valid email address:",
                parse_mode="HTML"
            )
            return

    # Track the edit for Admin transparency
    edited_fields = user_data.get("edited_fields", [])
    if field not in edited_fields:
        edited_fields.append(field)
    
    # Save the overwritten value
    await state.update_data({field: new_value, "edited_fields": edited_fields})
    
    # Return directly to the review state
    await state.set_state(ReviewFlow.reviewing_data)
    
    updated_data = await state.get_data()
    await message.answer(
        build_summary_text(updated_data),
        reply_markup=get_review_keyboard(),
        parse_mode="HTML"
    )

@router.callback_query(ReviewFlow.reviewing_data, F.data == "submit_to_admin")
async def process_submit(callback: types.CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    
    # 1. Delivery Metadata
    submission_id = str(uuid.uuid4())[:8].upper()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 2. Track Candidate Edits indicating MRZ override occurrences
    edited_list = user_data.get("edited_fields", [])
    edited_text = ", ".join(edited_list) if edited_list else "None (Pure MRZ)"
    
    # 3. Compile Formatting Admin Payload
    tg_id = user_data.get("telegram_id", "Unknown")
    tg_username = user_data.get("telegram_username", "None")
    tg_mention = f"@{tg_username}" if tg_username != "None" else "No Username"
    
    admin_text = f"""
🚨 <b>New Candidate Submission</b>
🆔 <b>Submission ID:</b> {submission_id}
🕒 <b>Timestamp:</b> {timestamp}

🤖 <b>Telegram ID:</b> <code>{tg_id}</code>
🔗 <b>Telegram Profile:</b> {tg_mention}

📧 <b>Email:</b> {user_data.get('email', 'Missing')}
📱 <b>Phone Number:</b> {user_data.get('phone_number', 'Missing')}
📄 <b>Document Type:</b> {user_data.get('doc_type', 'Unknown')}
👤 <b>First Name:</b> {user_data.get('first_name', 'Missing')}
👤 <b>Last Name:</b> {user_data.get('last_name', 'Missing')}
🛂 <b>Document Number:</b> {user_data.get('passport_or_document_number', 'Missing')}
📆 <b>Date of Birth:</b> {user_data.get('date_of_birth', 'Missing')}
⏳ <b>Expiry Date:</b> {user_data.get('expiry_date', 'Missing')}
⚧ <b>Sex:</b> {user_data.get('sex', 'Missing')}
🌍 <b>Nationality:</b> {user_data.get('nationality', 'Missing')}
🆔 <b>Personal Number:</b> {user_data.get('personal_number', 'Missing')}

⚠️ <b>Candidate Edited Fields:</b> {edited_text}
"""
    try:
        # 4. Compile Original Telegram Media without needing to hold local temp files
        media = []
        front_image = user_data.get("front_image")
        mrz_image = user_data.get("mrz_image")
        
        # Only use unique file_ids
        if front_image:
            media.append(InputMediaPhoto(media=front_image))
        if mrz_image and mrz_image != front_image:
            media.append(InputMediaPhoto(media=mrz_image))
            
        # Attach the compiled payload to the caption of the first image
        if media:
            media[0].caption = admin_text
            media[0].parse_mode = "HTML"
            await callback.bot.send_media_group(chat_id=ADMIN_CHAT_ID, media=media)
        else:
            await callback.bot.send_message(chat_id=ADMIN_CHAT_ID, text=admin_text, parse_mode="HTML")
            
        # 5. Notify Candidate & Wipe Session
        await callback.message.edit_text(
            f"✅ <b>Submission Successful!</b>\n\nYour extraction details and documents have been securely forwarded to the administration team.\n"
            f"Your Submission Reference is: <code>{submission_id}</code>",
            parse_mode="HTML"
        )
        await state.clear()
        
    except Exception as e:
        await callback.message.answer(f"❌ An error occurred while delivering your data to the admin: {e}")
