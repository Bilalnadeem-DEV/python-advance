
import re
import json


# ==================================================
# STEP 1: MESSY DOCUMENT
# ==================================================

messy = """
   SCHOOL HANDBOOK 2026        Page 3 of 10

Late    assignments   lose 10%
of marks per day.


   SCHOOL HANDBOOK 2026        Page 4 of 10
Date: 2026-01-15
"""


print("========== ORIGINAL TEXT ==========")
print(repr(messy))


# ==================================================
# STEP 2: TEXT CLEANING
# ==================================================

def clean(text):

    # Remove repeated document headers
    text = re.sub(
        r"SCHOOL HANDBOOK 2026",
        "",
        text
    )

    # Remove page numbers
    text = re.sub(
        r"Page \d+ of \d+",
        "",
        text
    )

    # Remove the word Date: but keep the actual date
    text = re.sub(
        r"Date:\s*",
        "",
        text
    )

    # Replace multiple spaces and newlines with one space
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    # Remove spaces from beginning and end
    text = text.strip()

    return text


cleaned_text = clean(messy)


print("\n========== CLEANED TEXT ==========")
print(cleaned_text)


# ==================================================
# STEP 3: EXTRACT METADATA
# ==================================================

def extract_metadata(text):

    # Find document title
    title = re.search(
        r"SCHOOL HANDBOOK \d{4}",
        text
    )

    # Find date
    date = re.search(
        r"\d{4}-\d{2}-\d{2}",
        text
    )

    # Return extracted information
    metadata = {

        "title": title.group() if title else None,

        "date": date.group() if date else None

    }

    return metadata


metadata = extract_metadata(messy)


print("\n========== METADATA ==========")
print(json.dumps(metadata, indent=4))


# ==================================================
# STEP 4: CREATE FINAL DOCUMENT
# Combine cleaned text and metadata
# ==================================================

final_document = {

    "content": cleaned_text,

    "metadata": metadata

}


print("\n========== FINAL DOCUMENT ==========")
print(json.dumps(final_document, indent=4))


# ==================================================
# STEP 5: SAVE CLEANED DOCUMENT
# ==================================================

with open("cleaned_document.json", "w") as f:

    json.dump(
        final_document,
        f,
        indent=4
    )


print("\nCleaned document saved successfully!")
