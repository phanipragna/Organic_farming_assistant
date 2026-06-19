import pickle
import os
from django.conf import settings

def load_model():
    model_path = settings.ML_MODEL_PATH
    
    if not os.path.exists(model_path):
        return None
    
    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        return model
    except Exception as e:
        print(f"Error loading model: {e}")
        return None

def predict_crops(soil_data):
    model = load_model()
    
    if model is None:
        return None
    
    try:
        predictions = model.predict_proba([soil_data])
        crops = model.classes_
        
        results = []
        for i, crop in enumerate(crops):
            results.append({
                'crop': crop,
                'probability': predictions[0][i]
            })
        
        results.sort(key=lambda x: x['probability'], reverse=True)
        
        return results
    except Exception as e:
        print(f"Error during prediction: {e}")
        return None