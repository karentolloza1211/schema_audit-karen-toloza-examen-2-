import random

def generate_numbers(min_val, max_val, quantity):
    """
    Generates a list of unique random numbers ordered from lowest to highest.
    """
    # random.sample extracts unique elements without replacement
    numbers = random.sample(range(min_val, max_val + 1), quantity)
    numbers.sort()
    return numbers

def validate_numbers(numbers_list, min_val, max_val, quantity):
    """
    Validates if the user's input list complies with all the lottery rules.
    """
    # Rule 1: Check if the quantity of numbers is correct
    if len(numbers_list) != quantity:
        return False, f"You must choose exactly {quantity} numbers."
    
    # Rule 2: Check if all numbers are within the allowed range
    for num in numbers_list:
        if num < min_val or num > max_val:
            return False, f"Number {num} is out of range ({min_val}-{max_val})."
            
    # Rule 3: Check if there are duplicate numbers
    # set() removes duplicates; if length changes, it means duplicates existed
    if len(set(numbers_list)) != len(numbers_list):
        return False, "Duplicate numbers are not allowed."
        
    return True, "Valid combination."

def determine_prize(hits):
    """
    Returns the prize tier and category based on the number of matching numbers.
    """
    if hits == 3:
        return "Small Prize"
    elif hits == 4:
        return "Medium Prize"
    elif hits == 5:
        return "Big Prize"
    elif hits == 6:
        return "JACKPOT!"
    else:
        return "No Prize"

def simulate_single_ticket(user_numbers, winning_numbers):
    """
    Compares one ticket against the winning combination and returns hits and prize.
    """
    # Find common elements using set intersection (&)
    hits_set = set(user_numbers) & set(winning_numbers)
    hits_count = len(hits_set)
    prize = determine_prize(hits_count)
    return hits_count, prize