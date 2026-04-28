from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import numpy as np
import joblib
import os
import re

# Load the model
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'sentimen_model.h5')
TOKENIZER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'tokenizer.pkl')
LABEL_ENCODER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'label_encoder.pkl')

def load_models():
    """Load all required models"""
    try:
        from tensorflow.keras.models import load_model
        import pickle
        
        model = load_model(MODEL_PATH)
        tokenizer = pickle.load(open(TOKENIZER_PATH, 'rb'))
        label_encoder = pickle.load(open(LABEL_ENCODER_PATH, 'rb'))
        
        return model, tokenizer, label_encoder
    except:
        return None, None, None

def index(request):
    """Home page with sentiment analysis form"""
    return render(request, 'sentimen/index.html')

@csrf_exempt
def analyze(request):
    """Handle sentiment analysis request"""
    if request.method == 'POST':
        try:
            text = request.POST.get('text', '')
            
            if not text:
                return JsonResponse({
                    'success': False,
                    'error': 'Teks tidak boleh kosong'
                })
            
            # Text preprocessing
            text = text.lower()
            text = re.sub(r'[^\w\s]', '', text)
            text = re.sub(r'\d+', '', text)
            text = text.strip()
            
            # Load models
            model, tokenizer, label_encoder = load_models()
            
            if model is None:
                return JsonResponse({
                    'success': False,
                    'error': 'Model belum dimuat. Silakan training model terlebih dahulu.'
                })
            
            # Tokenize and pad
            from tensorflow.keras.preprocessing.sequence import pad_sequences
            sequences = tokenizer.texts_to_sequences([text])
            X = pad_sequences(sequences, maxlen=100, padding='post', truncating='post')
            
            # Predict
            prediction = model.predict(X, verbose=0)
            predicted_class = np.argmax(prediction[0])
            confidence = float(np.max(prediction[0]))
            
            # Map to label
            sentiment = label_encoder.inverse_transform([predicted_class])[0]
            
            # Get all probabilities
            probabilities = {
                label_encoder.inverse_transform([i])[0]: float(prediction[0][i])
                for i in range(len(prediction[0]))
            }
            
            return JsonResponse({
                'success': True,
                'sentiment': sentiment,
                'confidence': round(confidence, 4),
                'probabilities': probabilities
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})