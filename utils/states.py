from aiogram.fsm.state import State, StatesGroup

class Registration(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()

class OrderPhone(StatesGroup):
    waiting_for_installment_month = State()
    waiting_for_initial_payment = State()
    waiting_for_passport = State()
    waiting_for_location = State()
    waiting_for_memory_selection = State()
    waiting_for_delivery_choice = State()

class AdminStates(StatesGroup):
    # Phone management
    waiting_for_brand = State()
    waiting_for_model = State()
    waiting_for_price = State()
    waiting_for_memory = State()
    waiting_for_color = State()
    waiting_for_battery = State()
    waiting_for_camera = State()
    waiting_for_imei1 = State()
    waiting_for_imei2 = State()
    waiting_for_condition = State()
    waiting_for_image = State()
    
    # Order management
    waiting_for_order_decision = State()
    waiting_for_imei_confirm = State()
