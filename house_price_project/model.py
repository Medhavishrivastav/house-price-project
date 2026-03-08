import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score

# Load dataset
data = pd.read_csv("dataset.csv")

# Features and target
X = data[['BHK', 'Furnishing', 'Sqft', 'Oldyears', 'Floor']]
y = data['Price']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = LinearRegression()
model.fit(X_train, y_train)

# Prediction function
def predict_price(bhk, furnishing, sqft, oldyears, floor, location):

    input_data = pd.DataFrame({
        'BHK':[bhk],
        'Furnishing':[furnishing],
        'Sqft':[sqft],
        'Oldyears':[oldyears],
        'Floor':[floor]
    })

    prediction = model.predict(input_data)[0]

    # Location price adjustment
    location_price = {
"Hyderabad":500000,
"Bengaluru":800000,
"Chennai":400000,
"Mumbai":1200000,
"Delhi":900000,
"Pune":700000,
"Kolkata":450000,
"Ahmedabad":350000,
"Jaipur":300000,
"Visakhapatnam":320000
}

    prediction = prediction + location_price.get(location, 0)

    return round(prediction,2)

# Calculate accuracy
y_pred = model.predict(X_test)
accuracy = r2_score(y_test, y_pred)

def get_accuracy():
    return round(accuracy * 100, 2)