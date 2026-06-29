import os

try:
    import joblib
except ImportError:
    joblib = None


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, '..', 'ml', 'models', 'model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, '..', 'ml', 'models', 'vectorizer.pkl')

model = None
vectorizer = None
load_error = None


def _load_model_artifacts():
    global model, vectorizer, load_error

    if model is not None and vectorizer is not None:
        return model, vectorizer

    if load_error:
        return None, None

    if joblib is None:
        load_error = 'joblib is not installed.'
        return None, None

    if not os.path.exists(MODEL_PATH) or not os.path.exists(VECTORIZER_PATH):
        load_error = 'ML model artifacts are missing.'
        return None, None

    try:
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)
    except Exception as exc:
        load_error = str(exc)
        model = None
        vectorizer = None

    return model, vectorizer


def analyze_comment_toxicity(text):
    try:
        loaded_model, loaded_vectorizer = _load_model_artifacts()
        probability = 0.0
        text_lower = text.lower()

        high_words = ['fuck', 'kill', 'die', 'bitch', 'asshole']
        medium_words = ['stupid', 'dumb', 'idiot', 'nonsense', 'useless']

        if any(word in text_lower for word in high_words):
            severity = 'HIGH'
            is_toxic = True
            probability = 0.9
        elif any(word in text_lower for word in medium_words):
            severity = 'MEDIUM'
            is_toxic = True
            probability = 0.7
        elif loaded_model is not None and loaded_vectorizer is not None:
            vectorized = loaded_vectorizer.transform([text])
            probability = float(loaded_model.predict_proba(vectorized)[0][1])
            is_toxic = probability >= 0.5

            if probability >= 0.85:
                severity = 'HIGH'
            elif probability >= 0.60:
                severity = 'MEDIUM'
            else:
                severity = 'LOW'
        else:
            is_toxic = False
            severity = 'LOW'

        return {
            'is_toxic': is_toxic,
            'toxicity_score': float(probability),
            'severity': severity,
        }
    except Exception:
        return {
            'is_toxic': False,
            'toxicity_score': 0.0,
            'severity': 'LOW',
        }
