# Quick Setup Guide

## Step-by-Step Installation

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Run server
python manage.py runserver
```

### 2. ML Model Training

```bash
# Download train.csv from Kaggle
# Place it in ml/data/train.csv

# Navigate to ml directory
cd ml

# Train model
python train_model.py
```

### 3. Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

## Access Points

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin

## Default Admin Login

Use the superuser credentials created during setup.

## Testing the System

1. Create a user account
2. Upload a post with an image
3. Comment on posts (try both safe and toxic comments)
4. Check your profile for strike count
5. Report a comment
6. Login as admin to review reports

## Common Issues

### Model Not Found Error
- Ensure you've trained the model: `python ml/train_model.py`
- Check that `ml/models/model.pkl` and `ml/models/vectorizer.pkl` exist

### CORS Errors
- Ensure backend is running on port 8000
- Check CORS settings in `backend/instaguardian/settings.py`

### Media Files Not Loading
- Ensure `media/` directory exists in project root
- Check `MEDIA_ROOT` in Django settings

