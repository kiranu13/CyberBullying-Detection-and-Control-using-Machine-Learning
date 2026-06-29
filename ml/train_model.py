"""
Machine Learning Model Training Script for InstaGuardian

This script trains a toxicity detection model using:
- Dataset: Kaggle Jigsaw Toxic Comment Classification
- Algorithm: TF-IDF Vectorization + Logistic Regression
- Classical ML approach (no deep learning)

The model classifies comments as:
- 0: SAFE
- 1: TOXIC

Training Process:
1. Load and preprocess Kaggle dataset
2. Sample 5,000-10,000 rows
3. Split into train/test (80:20)
4. Train Logistic Regression with TF-IDF
5. Evaluate and save model
"""

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
from pathlib import Path

# Set random seed for reproducibility
np.random.seed(42)

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
ML_DIR = BASE_DIR / 'ml'
MODEL_DIR = ML_DIR / 'models'
DATA_DIR = ML_DIR / 'data'

# Create directories
MODEL_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / 'model.pkl'
VECTORIZER_PATH = MODEL_DIR / 'vectorizer.pkl'


def load_and_preprocess_data(csv_path, sample_size=8000):
    """
    Load Kaggle Jigsaw dataset and preprocess.
    
    Args:
        csv_path: Path to train.csv from Kaggle
        sample_size: Number of rows to sample (5000-10000)
    
    Returns:
        X: Comment texts
        y: Binary labels (0=SAFE, 1=TOXIC)
    """
    print(f"Loading dataset from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Jigsaw dataset has multiple toxicity labels
    # Combine them into binary: if any label is 1, comment is TOXIC
    toxicity_columns = ['toxic', 'severe_toxic', 'obscene', 'threat', 'insult', 'identity_hate']
    
    if all(col in df.columns for col in toxicity_columns):
        df['is_toxic'] = df[toxicity_columns].max(axis=1)
    else:
        # If columns don't match, use first toxicity column
        toxic_col = [col for col in df.columns if 'toxic' in col.lower()]
        if toxic_col:
            df['is_toxic'] = df[toxic_col[0]]
        else:
            raise ValueError("Could not find toxicity columns in dataset")
    
    # Select only comment_text and is_toxic
    df = df[['comment_text', 'is_toxic']].copy()
    df.columns = ['text', 'is_toxic']
    
    # Remove null values
    df = df.dropna()
    
    # Sample data (5000-10000 rows)
    if len(df) > sample_size:
        # Balance the dataset
        toxic_df = df[df['is_toxic'] == 1]
        safe_df = df[df['is_toxic'] == 0]
        
        # Sample equal amounts from each class
        min_samples = min(len(toxic_df), len(safe_df), sample_size // 2)
        toxic_sample = toxic_df.sample(n=min_samples, random_state=42)
        safe_sample = safe_df.sample(n=min_samples, random_state=42)
        
        df = pd.concat([toxic_sample, safe_sample]).sample(frac=1, random_state=42).reset_index(drop=True)
    
    print(f"Dataset loaded: {len(df)} samples")
    print(f"Toxic: {df['is_toxic'].sum()}, Safe: {(df['is_toxic'] == 0).sum()}")
    
    X = df['text'].values
    y = df['is_toxic'].values.astype(int)
    
    return X, y


def train_model(X_train, y_train):
    """
    Train TF-IDF + Logistic Regression model.
    
    Args:
        X_train: Training text data
        y_train: Training labels
    
    Returns:
        vectorizer: Fitted TF-IDF vectorizer
        model: Trained Logistic Regression model
    """
    print("\nTraining TF-IDF Vectorizer...")
    # TF-IDF with common parameters
    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),  # Unigrams and bigrams
        min_df=2,
        max_df=0.95,
        stop_words='english'
    )
    
    X_train_tfidf = vectorizer.fit_transform(X_train)
    print(f"TF-IDF matrix shape: {X_train_tfidf.shape}")
    
    print("\nTraining Logistic Regression model...")
    model = LogisticRegression(
        max_iter=1000,
        random_state=42,
        class_weight='balanced'  # Handle class imbalance
    )
    
    model.fit(X_train_tfidf, y_train)
    print("Model training completed!")
    
    return vectorizer, model


def evaluate_model(model, vectorizer, X_test, y_test):
    """
    Evaluate model performance.
    
    Args:
        model: Trained model
        vectorizer: Fitted vectorizer
        X_test: Test text data
        y_test: Test labels
    
    Returns:
        dict: Evaluation metrics
    """
    print("\nEvaluating model...")
    X_test_tfidf = vectorizer.transform(X_test)
    y_pred = model.predict(X_test_tfidf)
    y_pred_proba = model.predict_proba(X_test_tfidf)[:, 1]
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    
    print("\n" + "="*50)
    print("MODEL EVALUATION METRICS")
    print("="*50)
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print("="*50)
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1
    }


def save_model(vectorizer, model):
    """Save trained model and vectorizer."""
    print(f"\nSaving model to {MODEL_PATH}...")
    joblib.dump(model, MODEL_PATH)
    
    print(f"Saving vectorizer to {VECTORIZER_PATH}...")
    joblib.dump(vectorizer, VECTORIZER_PATH)
    
    print("Model and vectorizer saved successfully!")


def main():
    """
    Main training pipeline.
    
    Usage:
        python train_model.py
    
    Make sure train.csv from Kaggle Jigsaw dataset is in ml/data/ directory.
    """
    print("="*50)
    print("InstaGuardian ML Model Training")
    print("Algorithm: TF-IDF + Logistic Regression")
    print("="*50)
    
    # Dataset path
    csv_path = DATA_DIR / 'train.csv'
    
    if not csv_path.exists():
        print(f"\nERROR: Dataset not found at {csv_path}")
        print("Please download 'train.csv' from Kaggle Jigsaw Toxic Comment Classification")
        print("and place it in the ml/data/ directory.")
        return
    
    # Load and preprocess data
    X, y = load_and_preprocess_data(csv_path, sample_size=8000)
    
    # Train-test split (80:20)
    print("\nSplitting data into train/test (80:20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    
    # Train model
    vectorizer, model = train_model(X_train, y_train)
    
    # Evaluate model
    metrics = evaluate_model(model, vectorizer, X_test, y_test)
    
    # Save model
    save_model(vectorizer, model)
    
    print("\n" + "="*50)
    print("Training completed successfully!")
    print("="*50)


if __name__ == '__main__':
    main()

