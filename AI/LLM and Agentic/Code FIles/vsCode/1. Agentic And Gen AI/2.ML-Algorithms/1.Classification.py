from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import matplotlib.pyplot as plt
from collections import Counter


# Training emails
emails = [
    "My order arrived damaged",
    "Refund still not received",
    "Where is my parcel?",
    "Package is late by a week",
    "I was charged twice",
    "Wrong amount on my card",
    "Item broken in the box",
    "Delivery has not come yet"
]

# Email categories
labels = [
    "refund", "refund",
    "delivery", "delivery",
    "billing", "billing",
    "refund", "delivery"
]

# Test Emails:
test_emails = [
    "Where is my package? Delivery is late",
    "I was charged twice for one book",
    "The item arrived broken"
]


# Train the machine learning model
router = make_pipeline(
    TfidfVectorizer(),
    LogisticRegression(max_iter=1000)
)

router.fit(emails, labels)

predictions = router.predict(test_emails)

# Display results
for email, category in zip(test_emails, predictions):
    print("Email:", email)
    print("Category:", category)
    print("-" * 40)

