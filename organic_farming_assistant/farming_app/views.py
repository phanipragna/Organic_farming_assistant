from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
import pickle
import os
import logging
from django.conf import settings
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import translation
from django.views.decorators.http import require_POST

from .models import UserProfile, SoilRecord, ReadinessAssessment, CropRecommendation
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, SoilAnalysisForm, ReadinessAssessmentForm
from .utils import calculate_soil_health_score, calculate_organic_readiness_score, get_transition_plan, get_cost_estimation
from .i18n import SUPPORTED_LANGUAGES, translate_message, translate_text

logger = logging.getLogger(__name__)

FORM_FIELD_LABELS = {
    'username': 'Username',
    'email': 'Email',
    'password': 'Password',
    'password1': 'Password',
    'password2': 'Password confirmation',
    'soil_ph': 'Soil pH (0-14)',
    'nitrogen': 'Nitrogen (mg/kg)',
    'phosphorus': 'Phosphorus (mg/kg)',
    'potassium': 'Potassium (mg/kg)',
    'organic_carbon': 'Organic Carbon (%)',
    'chemical_fertilizer_usage': 'Current Chemical Fertilizer Usage',
}


def add_form_errors(request, form):
    with translation.override('en'):
        form_errors = {
            field_name: list(errors)
            for field_name, errors in form.errors.items()
        }

    for field_name, errors in form_errors.items():
        field = form.fields.get(field_name)
        label = FORM_FIELD_LABELS.get(field_name, field.label if field else field_name)
        translated_label = translate_text(request, label)
        for error in errors:
            error_text = str(error)
            choice_prefix = 'Select a valid choice. '
            choice_suffix = ' is not one of the available choices.'
            if error_text.startswith(choice_prefix) and error_text.endswith(choice_suffix):
                choice = error_text[len(choice_prefix):-len(choice_suffix)]
                translated_error = translate_message(
                    request,
                    'Select a valid choice. {value} is not one of the available choices.',
                    value=choice,
                )
            else:
                translated_error = translate_text(request, error_text)
            messages.error(request, f'{translated_label}: {translated_error}')


def is_form_valid(form):
    with translation.override('en'):
        return form.is_valid()


def home(request):
    """Home page view"""
    return render(request, 'base.html')

@require_POST
def set_language(request):
    """Persist a supported language for this browser and current session."""
    language = request.POST.get('language')
    next_url = request.POST.get('next', '')
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = '/'

    response = redirect(next_url)
    if language not in SUPPORTED_LANGUAGES:
        messages.error(request, translate_text(request, 'A valid language must be selected.'))
        return response

    request.session['language'] = language
    response.set_cookie(
        'preferred_language',
        language,
        max_age=60 * 60 * 24 * 365,
        httponly=True,
        secure=request.is_secure(),
        samesite='Lax',
    )
    return response

def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if is_form_valid(form):
            user = form.save()
            UserProfile.objects.create(user=user, farm_size=0, state="")
            messages.success(request, translate_text(request, 'Account created successfully! Please login.'))
            return redirect('login')
        else:
            add_form_errors(request, form)
    else:
        form = UserRegistrationForm()
    
    return render(request, 'register.html', {'form': form})

def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if is_form_valid(form):
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, translate_message(request, 'Welcome back, {username}!', username=username))
                return redirect('dashboard')
            else:
                messages.error(request, translate_text(request, 'Invalid username or password.'))
        else:
            add_form_errors(request, form)
    else:
        form = UserLoginForm()
    
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, translate_text(request, 'You have been logged out successfully.'))
    return redirect('login')

@login_required(login_url='login')
def dashboard(request):
    """Dashboard view showing all user data"""
    try:
        user_profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        user_profile = UserProfile.objects.create(user=request.user, farm_size=0, state="")
    
    soil_records = SoilRecord.objects.filter(user=request.user).order_by('-created_at')
    readiness_assessments = ReadinessAssessment.objects.filter(user=request.user).order_by('-created_at')
    crop_recommendations = CropRecommendation.objects.filter(user=request.user).order_by('-created_at')
    
    latest_soil = soil_records.first()
    latest_readiness = readiness_assessments.first()
    latest_crop = crop_recommendations.first()
    
    context = {
        'user_profile': user_profile,
        'latest_soil': latest_soil,
        'latest_readiness': latest_readiness,
        'latest_crop': latest_crop,
        'soil_records': soil_records,
        'readiness_assessments': readiness_assessments,
        'crop_recommendations': crop_recommendations,
    }
    
    return render(request, 'dashboard.html', context)

@login_required(login_url='login')
def soil_analysis(request):
    """Soil analysis form view"""
    if request.method == 'POST':
        form = SoilAnalysisForm(request.POST)
        if is_form_valid(form):
            soil_record = form.save(commit=False)
            soil_record.user = request.user
            
            soil_health_score = calculate_soil_health_score(
                soil_record.soil_ph,
                soil_record.nitrogen,
                soil_record.phosphorus,
                soil_record.potassium,
                soil_record.organic_carbon
            )
            soil_record.soil_health_score = soil_health_score
            soil_record.save()
            
            messages.success(request, translate_message(
                request,
                'Soil analysis completed! Health Score: {score}/100',
                score=f'{soil_health_score:.2f}',
            ))
            return redirect('readiness')
        add_form_errors(request, form)
    else:
        form = SoilAnalysisForm()
    
    return render(request, 'soil_analysis.html', {'form': form})

@login_required(login_url='login')
def readiness_assessment(request):
    """Organic readiness assessment view"""
    latest_soil = SoilRecord.objects.filter(user=request.user).order_by('-created_at').first()
    
    if not latest_soil:
        messages.warning(request, 'Please complete soil analysis first.')
        return redirect('soil_analysis')
    
    if request.method == 'POST':
        form = ReadinessAssessmentForm(request.POST)
        if is_form_valid(form):
            readiness = form.save(commit=False)
            readiness.user = request.user
            readiness.soil_record = latest_soil
            
            organic_readiness_score = calculate_organic_readiness_score(
                latest_soil.soil_health_score,
                readiness.chemical_fertilizer_usage
            )
            readiness.organic_readiness_score = organic_readiness_score
            
            transition_stages = get_transition_plan(organic_readiness_score)
            readiness.transition_stages = transition_stages
            readiness.save()
            
            messages.success(request, translate_message(
                request,
                'Readiness Assessment completed! Readiness Score: {score}%',
                score=f'{organic_readiness_score:.2f}',
            ))
            return redirect('planner')
        add_form_errors(request, form)
    else:
        form = ReadinessAssessmentForm()
    
    context = {
        'form': form,
        'soil_record': latest_soil,
    }
    
    return render(request, 'readiness.html', context)

@login_required(login_url='login')
def transition_planner(request):
    """Transition plan view"""
    latest_readiness = ReadinessAssessment.objects.filter(user=request.user).order_by('-created_at').first()
    
    if not latest_readiness:
        messages.warning(request, 'Please complete readiness assessment first.')
        return redirect('readiness')
    
    context = {
        'readiness_assessment': latest_readiness,
        'transition_plan': latest_readiness.transition_stages,
    }
    
    return render(request, 'planner.html', context)

@login_required(login_url='login')
def crop_recommendations(request):
    """Crop recommendations view"""
    latest_soil = SoilRecord.objects.filter(user=request.user).order_by('-created_at').first()
    
    if not latest_soil:
        messages.warning(request, 'Please complete soil analysis first.')
        return redirect('soil_analysis')
    
    try:
        crop_rec = CropRecommendation.objects.filter(user=request.user).order_by('-created_at').first()
        
        if not crop_rec:
            crops = recommend_crops(latest_soil)
            estimated_cost = get_cost_estimation(crops[0]['name'], 6)
            
            crop_rec = CropRecommendation.objects.create(
                user=request.user,
                soil_record=latest_soil,
                recommended_crop_1=crops[0]['name'],
                confidence_1=crops[0]['confidence'],
                recommended_crop_2=crops[1]['name'],
                confidence_2=crops[1]['confidence'],
                recommended_crop_3=crops[2]['name'],
                confidence_3=crops[2]['confidence'],
                estimated_cost=estimated_cost,
            )
    
    except Exception:
        logger.exception('Error loading crop recommendations')
        messages.error(request, translate_text(
            request,
            'Unable to load crop recommendations. Please try again later.',
        ))
        crop_rec = None
    
    context = {
        'crop_recommendation': crop_rec,
        'soil_record': latest_soil,
    }
    
    return render(request, 'recommendations.html', context)

def recommend_crops(soil_record):
    """
    Recommend crops using trained Random Forest model.
    If model not found, use rule-based recommendations.
    """
    
    crops = ['Groundnut', 'Millets', 'Red Gram', 'Cotton']
    
    model_path = settings.ML_MODEL_PATH
    
    if os.path.exists(model_path):
        try:
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            soil_data = [[
                soil_record.soil_ph,
                soil_record.nitrogen,
                soil_record.phosphorus,
                soil_record.potassium,
                soil_record.organic_carbon
            ]]
            
            probabilities = model.predict_proba(soil_data)[0]
            
            crop_recommendations = []
            for i, crop in enumerate(crops):
                crop_recommendations.append({
                    'name': crop,
                    'confidence': round(probabilities[i] * 100, 2)
                })
            
            crop_recommendations.sort(key=lambda x: x['confidence'], reverse=True)
            return crop_recommendations[:3]
        
        except Exception as e:
            print(f"Error loading model: {e}")
    
    scores = {
        'Groundnut': calculate_crop_suitability(soil_record, 'Groundnut'),
        'Millets': calculate_crop_suitability(soil_record, 'Millets'),
        'Red Gram': calculate_crop_suitability(soil_record, 'Red Gram'),
        'Cotton': calculate_crop_suitability(soil_record, 'Cotton'),
    }
    
    sorted_crops = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
    recommendations = [
        {'name': crop, 'confidence': round(score, 2)}
        for crop, score in sorted_crops[:3]
    ]
    
    return recommendations

def calculate_crop_suitability(soil_record, crop):
    """
    Calculate crop suitability score based on soil parameters.
    """
    
    crop_requirements = {
        'Groundnut': {
            'ph_range': (6.0, 7.5),
            'nitrogen': (200, 400),
            'phosphorus': (15, 45),
            'potassium': (100, 250),
            'organic_carbon': (0.4, 1.0),
        },
        'Millets': {
            'ph_range': (5.5, 7.5),
            'nitrogen': (150, 300),
            'phosphorus': (10, 30),
            'potassium': (100, 300),
            'organic_carbon': (0.3, 0.8),
        },
        'Red Gram': {
            'ph_range': (6.0, 8.0),
            'nitrogen': (180, 400),
            'phosphorus': (15, 40),
            'potassium': (120, 300),
            'organic_carbon': (0.5, 1.2),
        },
        'Cotton': {
            'ph_range': (6.0, 7.5),
            'nitrogen': (250, 500),
            'phosphorus': (20, 50),
            'potassium': (150, 350),
            'organic_carbon': (0.6, 1.2),
        },
    }
    
    requirements = crop_requirements.get(crop, crop_requirements['Groundnut'])
    
    score = 0
    
    ph_min, ph_max = requirements['ph_range']
    if ph_min <= soil_record.soil_ph <= ph_max:
        score += 20
    elif ph_min - 0.5 <= soil_record.soil_ph <= ph_max + 0.5:
        score += 10
    
    n_min, n_max = requirements['nitrogen']
    if n_min <= soil_record.nitrogen <= n_max:
        score += 20
    elif n_min - 50 <= soil_record.nitrogen <= n_max + 50:
        score += 10
    
    p_min, p_max = requirements['phosphorus']
    if p_min <= soil_record.phosphorus <= p_max:
        score += 20
    elif p_min - 5 <= soil_record.phosphorus <= p_max + 5:
        score += 10
    
    k_min, k_max = requirements['potassium']
    if k_min <= soil_record.potassium <= k_max:
        score += 20
    elif k_min - 30 <= soil_record.potassium <= k_max + 30:
        score += 10
    
    oc_min, oc_max = requirements['organic_carbon']
    if oc_min <= soil_record.organic_carbon <= oc_max:
        score += 20
    elif oc_min - 0.2 <= soil_record.organic_carbon <= oc_max + 0.2:
        score += 10
    
    return min(score, 100)