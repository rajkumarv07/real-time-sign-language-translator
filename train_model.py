import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

# Load data
X = []
y = []

for gesture in os.listdir("gesture_data"):
    gesture_dir = os.path.join("gesture_data", gesture)
    for file in os.listdir(gesture_dir):
        if file.endswith(".npy"):
            data = np.load(os.path.join(gesture_dir, file))
            X.append(data)
            y.append(gesture.replace("_", " "))

X = np.array(X)
y = np.array(y)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

# Train model
print(f"Training on {len(X_train)} samples...")
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    min_samples_split=5,
    random_state=42
)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model
joblib.dump(model, "gesture_model.pkl")
print("\n✅ Model saved as gesture_model.pkl")
