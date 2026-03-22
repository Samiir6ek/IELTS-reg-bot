from aiogram.fsm.state import State, StatesGroup

class DocUploadFlow(StatesGroup):
    waiting_for_phone = State()
    waiting_for_email = State()
    choosing_document_type = State()
    
    # Passport flow
    waiting_for_passport_front = State()
    
    # ID Card flow
    waiting_for_id_front = State()
    waiting_for_id_mrz_back = State()

class ReviewFlow(StatesGroup):
    reviewing_data = State()
    editing_field = State()
