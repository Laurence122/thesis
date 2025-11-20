import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np

# Sample data for training (synthetic)
# Features: accuracy_score, reading_rate, mispronunciations (simulated)
# Labels: Beginner, Intermediate, Advanced

# Generate sample data
np.random.seed(42)
n_samples = 1000

accuracies = np.random.uniform(0, 1, n_samples)
rates = np.random.uniform(50, 200, n_samples)  # words per minute
mispronunciations = np.random.randint(0, 10, n_samples)

# Labels based on rules
labels = []
for acc, rate, mis in zip(accuracies, rates, mispronunciations):
    if acc > 0.8 and rate > 150 and mis < 2:
        labels.append('Advanced')
    elif acc > 0.5 and rate > 100 and mis < 5:
        labels.append('Intermediate')
    else:
        labels.append('Beginner')

# Features as text (for TF-IDF, but since numerical, combine into string)
features = [f"{acc} {rate} {mis}" for acc, rate, mis in zip(accuracies, rates, mispronunciations)]

# Vectorize
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(features)
y = labels

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = MultinomialNB()
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print(f"Model Accuracy: {accuracy_score(y_test, y_pred)}")

# Serialize model and vectorizer
with open('reading_level_model.pkl', 'wb') as f:
    pickle.dump((model, vectorizer), f)

print("Model trained and saved as reading_level_model.pkl")
