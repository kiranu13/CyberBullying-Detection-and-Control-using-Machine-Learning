# Dataset Directory

## Instructions

1. Download the Kaggle Jigsaw Toxic Comment Classification dataset
2. Extract `train.csv` from the dataset
3. Place `train.csv` in this directory (`ml/data/train.csv`)

## Dataset Source

- **Kaggle Competition**: Jigsaw Toxic Comment Classification Challenge
- **URL**: https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge
- **File**: train.csv

## Dataset Format

The dataset should contain:
- `comment_text`: The comment text
- `toxic`: Binary label (0 or 1)
- `severe_toxic`: Binary label
- `obscene`: Binary label
- `threat`: Binary label
- `insult`: Binary label
- `identity_hate`: Binary label

The training script will combine these labels into a single binary classification.

