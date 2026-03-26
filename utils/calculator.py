from config import INTEREST_6_MONTHS, INTEREST_12_MONTHS

def calculate_installment(price, initial_payment, months):
    """
    Calculates installment details.
    
    price: Total price of the phone
    initial_payment: Amount paid upfront
    months: 6 or 12
    
    Returns: {
        'remaining_sum': price - initial_payment,
        'interest_amount': (price - initial_payment) * (percent / 100),
        'total_sum': remaining + interest,
        'monthly_payment': total_sum / months
    }
    """
    remaining = price - initial_payment
    percent = INTEREST_6_MONTHS if months == 6 else INTEREST_12_MONTHS
    
    interest_amount = remaining * (percent / 100)
    total_to_pay = remaining + interest_amount
    monthly = total_to_pay / months
    
    return {
        'remaining_sum': remaining,
        'interest_amount': interest_amount,
        'total_sum': total_to_pay,
        'monthly_payment': monthly,
        'percent': percent
    }
