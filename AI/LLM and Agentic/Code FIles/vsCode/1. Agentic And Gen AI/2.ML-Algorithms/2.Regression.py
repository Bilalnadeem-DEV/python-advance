
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import numpy as np

# Training data (House sizes in square feet)
house_sizes = [
    [500],
    [700],
    [900],
    [1100],
    [1300],
    [1500],
    [1700],
    [1900]
]

# House prices (in thousands of dollars)
prices = [
    100,
    140,
    180,
    220,
    260,
    300,
    340,
    380
]

# Test data
test_houses = [
    [600],
    [1000],
    [1600]
]

# Train the machine learning model
router = make_pipeline(
    StandardScaler(),
    LinearRegression()
)

router.fit(house_sizes, prices)

# Predict house prices
predictions = router.predict(test_houses)

# Display results
for size, price in zip(test_houses, predictions):
    print("House Size:", size[0], "sq ft")
    print("Predicted Price:", round(price, 2), "thousand dollars")
    print("-" * 40)

# Plot training data
plt.scatter(
    np.array(house_sizes).flatten(),
    prices,
    color="blue",
    label="Training Data"
)

# Plot regression line
all_sizes = np.linspace(400, 2000, 100).reshape(-1, 1)
all_predictions = router.predict(all_sizes)

plt.plot(
    all_sizes,
    all_predictions,
    color="red",
    label="Regression Line"
)

# Plot test predictions
plt.scatter(
    np.array(test_houses).flatten(),
    predictions,
    color="green",
    marker="x",
    s=100,
    label="Predictions"
)

plt.title("House Price Prediction - Linear Regression")
plt.xlabel("House Size (Square Feet)")
plt.ylabel("Price (Thousand Dollars)")
plt.legend()
plt.show()
