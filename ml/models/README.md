# Trained Models Directory

## Files Generated After Training

After running `train_model.py`, this directory will contain:

- `model.pkl`: Trained Logistic Regression model
- `vectorizer.pkl`: Trained TF-IDF vectorizer

## Usage

These models are automatically loaded by the Django backend when analyzing comments.

## Regenerating Models

To retrain the models:
```bash
python train_model.py
```

The old models will be overwritten.

