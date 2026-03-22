import os
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext

from states import DocUploadFlow, ReviewFlow
from services.extraction import extract_mrz_data
from services.normalization import normalize_extracted_data
from services.file_manager import download_file, cleanup_files
from handlers.review_flow import build_summary_text
from utils.keyboards import get_review_keyboard

router = Router()

# ----------------- DOC TYPE SELECTION -----------------
@router.callback_query(DocUploadFlow.choosing_document_type, F.data == "doc_type_passport")
async def process_passport_selection(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(doc_type="Passport")
    await callback.message.edit_text("You selected: 🛂 Passport.")
    await state.set_state(DocUploadFlow.waiting_for_passport_front)
    await callback.message.answer(
        "🛂 Please upload a clear photo of the <b>front side</b> of your Passport where the MRZ (machine readable zone) is visible at the bottom:",
        parse_mode="HTML"
    )
    await callback.answer()

@router.callback_query(DocUploadFlow.choosing_document_type, F.data == "doc_type_id_card")
async def process_id_card_selection(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(doc_type="ID Card")
    await callback.message.edit_text("You selected: 🪪 ID Card.")
    await state.set_state(DocUploadFlow.waiting_for_id_front)
    await callback.message.answer(
        "🪪 Please upload a clear photo of the <b>front side</b> of your ID Card:",
        parse_mode="HTML"
    )
    await callback.answer()

# ----------------- PIPELINE FUNCTION -----------------
async def run_extraction_pipeline(message: types.Message, state: FSMContext, mrz_photo_id: str):
    """Common pipeline function to run MRZ extraction, normalization, cleanup, and transition."""
    await message.answer("⏳ Processing image and extracting MRZ data... Please wait.")
    
    # 1. Download image safely to temp folder
    file_path = await download_file(message.bot, mrz_photo_id)
    
    # 2. Extract purely deterministic MRZ data
    raw_extracted = extract_mrz_data(file_path)
    
    # 3. Cleanup temp file immediately to protect privacy
    cleanup_files([file_path])
    
    # 4. Normalize output variables
    normalized_data = normalize_extracted_data(raw_extracted)
    
    # 5. Store variables in State and prep track for manual edits
    await state.update_data(**normalized_data)
    await state.update_data(edited_fields=[])
    
    # 6. Push user strictly into the Review configuration
    await state.set_state(ReviewFlow.reviewing_data)
    
    current_state_data = await state.get_data()
    await message.answer(
        build_summary_text(current_state_data),
        reply_markup=get_review_keyboard(),
        parse_mode="HTML"
    )

# ----------------- PASSPORT FLOW -----------------
@router.message(DocUploadFlow.waiting_for_passport_front, F.photo)
async def process_passport_front(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(front_image=photo_id)
    # The passport MRZ is on the front page, so we parse it immediately
    await state.update_data(mrz_image=photo_id)
    await run_extraction_pipeline(message, state, mrz_photo_id=photo_id)

@router.message(DocUploadFlow.waiting_for_passport_front)
async def invalid_passport_front(message: types.Message):
    await message.answer("Please send a photo (do not send it as a file).")

# ----------------- ID CARD FLOW -----------------
@router.message(DocUploadFlow.waiting_for_id_front, F.photo)
async def process_id_front(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(front_image=photo_id)
    await state.set_state(DocUploadFlow.waiting_for_id_mrz_back)
    await message.answer(
        "✅ Front image received. Now, please upload a photo of the <b>Backside</b> (with MRZ) of your ID Card:",
        parse_mode="HTML"
    )

@router.message(DocUploadFlow.waiting_for_id_front)
async def invalid_id_front(message: types.Message):
    await message.answer("Please send a photo (do not send it as a file).")

@router.message(DocUploadFlow.waiting_for_id_mrz_back, F.photo)
async def process_id_mrz_back(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(mrz_image=photo_id)
    await run_extraction_pipeline(message, state, mrz_photo_id=photo_id)

@router.message(DocUploadFlow.waiting_for_id_mrz_back)
async def invalid_id_mrz_back(message: types.Message):
    await message.answer("Please send a photo.")
