
from datetime import datetime
import re


# =================================
# PART 1: DATE PARSING
# =================================

# Different date formats
DATE_FORMATS = [
    "%d/%m/%Y",      # 03/03/2027
    "%d-%m-%Y",      # 03-03-2027
    "%d %B %Y",      # 3 March 2027
    "%d %b %Y",      # 3 Mar 2027
    "%Y-%m-%d"       # 2027-03-03
]


# Function to convert date
def parse_date(raw):

    # If no date is provided
    if raw is None:
        return None

    # Try each date format
    for fmt in DATE_FORMATS:

        try:
            result = datetime.strptime(raw.strip(), fmt)

            return result.date()

        except ValueError:
            continue

    # If no format matches
    return None


# =================================
# PART 2: AMOUNT PARSING
# =================================

def parse_amount(raw):

    # Remove currency names, commas and spaces
    cleaned = re.sub(r"[^\d.]", "", raw)

    # Convert text into number
    return float(cleaned)


# =================================
# PART 3: TEST DATE PARSING
# =================================

print("\n========== DATE PARSING ==========")

dates = [
    "03/03/2027",
    "03-03-2027",
    "3 March 2027",
    "3 Mar 2027",
    "2027-03-03",
    "next Tuesday",
    None
]

for date_value in dates:

    result = parse_date(date_value)

    print(date_value, " -> ", result)


# =================================
# PART 4: TEST AMOUNT PARSING
# =================================

print("\n========== AMOUNT PARSING ==========")

amounts = [
    "PKR 12,500.00",
    "Rs. 5,000",
    "PKR 750",
    "Rs 25,500.50"
]

for amount in amounts:

    result = parse_amount(amount)

    print(amount, " -> ", result)
