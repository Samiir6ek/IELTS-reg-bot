from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_document_type_keyboard() -> InlineKeyboardMarkup:
    """Returns inline keyboard for selecting document type."""
    buttons = [
        [InlineKeyboardButton(text="🛂 Passport", callback_data="doc_type_passport")],
        [InlineKeyboardButton(text="🪪 ID Card", callback_data="doc_type_id_card")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_review_keyboard() -> InlineKeyboardMarkup:
    """Returns the inline keyboard for the strict confirmation or field overwriting."""
    buttons = [
        [
            InlineKeyboardButton(text="✏️ Email", callback_data="edit_email"),
            InlineKeyboardButton(text="✏️ Phone", callback_data="edit_phone_number")
        ],
        [
            InlineKeyboardButton(text="✏️ First Name", callback_data="edit_first_name"),
            InlineKeyboardButton(text="✏️ Last Name", callback_data="edit_last_name")
        ],
        [
            InlineKeyboardButton(text="✏️ Date of Birth", callback_data="edit_date_of_birth"),
            InlineKeyboardButton(text="✏️ Expiry Date", callback_data="edit_expiry_date")
        ],
        [
            InlineKeyboardButton(text="✏️ Sex", callback_data="edit_sex"),
            InlineKeyboardButton(text="✏️ Nationality", callback_data="edit_nationality")
        ],
        [
            InlineKeyboardButton(text="✏️ Doc Number", callback_data="edit_passport_or_document_number"),
            InlineKeyboardButton(text="✏️ Personal No.", callback_data="edit_personal_number")
        ],
        [InlineKeyboardButton(text="✅ Confirm & Submit", callback_data="submit_to_admin")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
