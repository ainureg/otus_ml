"""Обучение на восьми синтетических примерах из оригинальной лекции."""
import pickle
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

MODEL_PATH = Path(__file__).with_name("model.pkl")

X = np.array([
    [25, 50000, 1],
    [40, 150000, 1],
    [22, 20000, 0],
    [55, 80000, 0],
    [23, 30000, 1],
    [40, 75000, 0],
    [26, 120000, 1],
    [30, 60000, 0],
])
y = np.array([1, 1, 0, 0, 0, 1, 1, 0])


def train_model():
    model = LogisticRegression()
    model.fit(X, y)
    with MODEL_PATH.open("wb") as file:
        pickle.dump(model, file)
    print(f"Модель сохранена в {MODEL_PATH}")


if __name__ == "__main__":
    train_model()
