# Machine Learning Module

## Overview

This module contains the machine learning components for InstaGuardian's toxicity detection system.

## Files

- `train_model.py`: Training script for the toxicity detection model
- `data/`: Directory for Kaggle dataset (train.csv)
- `models/`: Directory for trained models (model.pkl, vectorizer.pkl)

## Dataset

**Source**: Kaggle Jigsaw Toxic Comment Classification Challenge
- Download from: https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge
- Place `train.csv` in `ml/data/train.csv`

## Training

Run the training script:
```bash
python train_model.py
```

The script will:
1. Load and preprocess the dataset
2. Sample 8,000 balanced rows
3. Split into train/test (80:20)
4. Train TF-IDF + Logistic Regression model
5. Evaluate and save models

## Model Files

After training, you'll have:
- `models/model.pkl`: Trained Logistic Regression model
- `models/vectorizer.pkl`: Trained TF-IDF vectorizer

These files are loaded by the Django backend for real-time inference.

## Algorithm Details

- **Vectorization**: TF-IDF with unigrams and bigrams
- **Classifier**: Logistic Regression with balanced class weights
- **Features**: 5,000 max features
- **Stop words**: English stop words removed

## Evaluation Metrics

The training script outputs:
- Accuracy
- Precision
- Recall
- F1-Score

Typical performance:
- Accuracy: ~0.85-0.90
- F1-Score: ~0.80-0.85

