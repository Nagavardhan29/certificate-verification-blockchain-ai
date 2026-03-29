import os
import cv2
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Path to dataset
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'dataset')
CATEGORIES = ['real', 'fake']
IMG_SIZE = (200, 200)

def load_images():
    data = []
    labels = []

    for category in CATEGORIES:
        folder_path = os.path.join(DATASET_DIR, category)
        label = CATEGORIES.index(category)  # real=0, fake=1

        for img_name in os.listdir(folder_path):
            img_path = os.path.join(folder_path, img_name)
            try:
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                img = cv2.resize(img, IMG_SIZE)
                data.append(img.flatten())  # flatten to 1D array
                labels.append(label)
            except Exception as e:
                print(f"Error loading {img_path}: {e}")

    return np.array(data), np.array(labels)

def train_model():
    X, y = load_images()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    clf = RandomForestClassifier(n_estimators=100)
    clf.fit(X_train, y_train)

    accuracy = clf.score(X_test, y_test)
    print(f"Model trained with accuracy: {accuracy * 100:.2f}%")

    # Save the model
    with open('model.pkl', 'wb') as f:
        pickle.dump(clf, f)
    print("Model saved as model.pkl")

if __name__ == "__main__":
    train_model()
