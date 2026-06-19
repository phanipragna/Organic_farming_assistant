import numpy as np

def calculate_soil_health_score(soil_ph, nitrogen, phosphorus, potassium, organic_carbon):
    """
    Calculate soil health score (0-100) based on soil parameters.
    
    Ideal ranges:
    - Soil pH: 6.0-7.5
    - Nitrogen: 280-560 mg/kg
    - Phosphorus: 22-45 mg/kg
    - Potassium: 150-240 mg/kg
    - Organic Carbon: 0.5-1.0%
    """
    
    score = 0
    
    if 6.0 <= soil_ph <= 7.5:
        score += 20
    elif 5.5 <= soil_ph <= 8.0:
        score += 10
    
    if 280 <= nitrogen <= 560:
        score += 20
    elif 200 <= nitrogen <= 700:
        score += 10
    
    if 22 <= phosphorus <= 45:
        score += 20
    elif 15 <= phosphorus <= 60:
        score += 10
    
    if 150 <= potassium <= 240:
        score += 20
    elif 100 <= potassium <= 300:
        score += 10
    
    if 0.5 <= organic_carbon <= 1.0:
        score += 20
    elif 0.3 <= organic_carbon <= 1.5:
        score += 10
    
    return min(score, 100)

def calculate_organic_readiness_score(soil_health_score, chemical_fertilizer_usage):
    """
    Calculate organic readiness score (0-100) based on soil health and fertilizer usage.
    """
    
    readiness = soil_health_score * 0.6
    
    fertilizer_factor = {
        'Low': 30,
        'Medium': 15,
        'High': 0
    }
    
    readiness += fertilizer_factor.get(chemical_fertilizer_usage, 0) * 0.4
    
    return min(readiness, 100)

def get_transition_plan(organic_readiness_score):
    """
    Generate transition plan based on organic readiness score.
    """
    
    stages = []
    
    if organic_readiness_score < 40:
        stages = [
            {
                'stage': 'Stage 1',
                'duration': '3-4 months',
                'activities': [
                    'Add compost to soil',
                    'Reduce chemical fertilizer usage',
                    'Conduct soil testing'
                ]
            },
            {
                'stage': 'Stage 2',
                'duration': '4-5 months',
                'activities': [
                    'Reduce chemical fertilizer by 50%',
                    'Introduce organic fertilizers',
                    'Plant cover crops'
                ]
            },
            {
                'stage': 'Stage 3',
                'duration': '5-6 months',
                'activities': [
                    'Complete chemical fertilizer elimination',
                    'Use only organic inputs',
                    'Implement crop rotation'
                ]
            }
        ]
    
    elif 40 <= organic_readiness_score < 70:
        stages = [
            {
                'stage': 'Stage 1',
                'duration': '2-3 months',
                'activities': [
                    'Reduce chemical fertilizer usage',
                    'Introduce vermicompost',
                    'Apply bio-fertilizers'
                ]
            },
            {
                'stage': 'Stage 2',
                'duration': '3-4 months',
                'activities': [
                    'Switch to organic pest management',
                    'Introduce green manure crops',
                    'Start composting'
                ]
            },
            {
                'stage': 'Stage 3',
                'duration': '2-3 months',
                'activities': [
                    'Complete transition to organic farming',
                    'Apply for organic certification',
                    'Maintain organic practices'
                ]
            }
        ]
    
    else:
        stages = [
            {
                'stage': 'Stage 1',
                'duration': '1-2 months',
                'activities': [
                    'Begin crop rotation planning',
                    'Prepare for organic certification',
                    'Document farming practices'
                ]
            },
            {
                'stage': 'Stage 2',
                'duration': '1-2 months',
                'activities': [
                    'Apply for organic certification',
                    'Implement advanced organic techniques',
                    'Build organic farming network'
                ]
            }
        ]
    
    return stages

def get_cost_estimation(crop_type, transition_duration_months):
    """
    Estimate transition cost in INR.
    """
    
    base_cost = {
        'Groundnut': 5000,
        'Millets': 4000,
        'Red Gram': 6000,
        'Cotton': 7000,
        'Default': 5000
    }
    
    cost = base_cost.get(crop_type, base_cost['Default'])
    
    compost_cost = 5000
    vermicompost_cost = 3000
    biofertilizer_cost = 2000
    
    total_cost = cost + compost_cost + vermicompost_cost + biofertilizer_cost
    
    return total_cost