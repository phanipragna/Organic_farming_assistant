import json
import re
from pathlib import Path

from django.test import TestCase
from django.contrib.auth.models import User
from .models import UserProfile, SoilRecord, ReadinessAssessment, CropRecommendation
from .i18n import SUPPORTED_LANGUAGES

class UserProfileTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.profile = UserProfile.objects.create(user=self.user, farm_size=5.0, state='Maharashtra')
    
    def test_profile_creation(self):
        self.assertEqual(self.profile.user.username, 'testuser')
        self.assertEqual(self.profile.farm_size, 5.0)

class SoilRecordTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.soil = SoilRecord.objects.create(
            user=self.user,
            soil_ph=7.0,
            nitrogen=300,
            phosphorus=25,
            potassium=200,
            organic_carbon=0.8
        )
    
    def test_soil_record_creation(self):
        self.assertEqual(self.soil.soil_ph, 7.0)


class MultilingualFeatureTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='farmer', password='Strongpass123!')
        UserProfile.objects.create(user=self.user)
        self.soil = SoilRecord.objects.create(
            user=self.user,
            soil_ph=6.8,
            nitrogen=300,
            phosphorus=30,
            potassium=190,
            organic_carbon=0.8,
            soil_health_score=80,
        )
        self.readiness = ReadinessAssessment.objects.create(
            user=self.user,
            soil_record=self.soil,
            chemical_fertilizer_usage='Low',
            organic_readiness_score=80,
            transition_stages=[
                {
                    'stage': 'Stage 1',
                    'duration': '1-2 months',
                    'activities': ['Begin crop rotation planning'],
                }
            ],
        )
        CropRecommendation.objects.create(
            user=self.user,
            soil_record=self.soil,
            recommended_crop_1='Groundnut',
            confidence_1=85,
            recommended_crop_2='Millets',
            confidence_2=75,
            recommended_crop_3='Red Gram',
            confidence_3=65,
            estimated_cost=15000,
        )

    def select_language(self, language, next_path='/dashboard/'):
        return self.client.post(
            '/set-language/',
            {'language': language, 'next': next_path},
        )

    def test_default_and_dynamic_content_languages(self):
        self.client.force_login(self.user)
        response = self.client.get('/dashboard/')
        self.assertContains(response, '<html lang="en">', html=False)
        self.assertContains(response, 'Soil Health')

        self.assertEqual(self.select_language('te', '/recommendations/').status_code, 302)
        response = self.client.get('/recommendations/')
        self.assertContains(response, '<html lang="te">', html=False)
        self.assertContains(response, 'సిఫార్సు చేసిన పంటలు')
        self.assertContains(response, 'వేరుశెనగ')
        self.assertNotContains(response, 'Groundnut')
        self.assertContains(self.client.get('/soil-analysis/'), 'నేల విశ్లేషణ')

        self.assertEqual(self.select_language('hi', '/planner/').status_code, 302)
        response = self.client.get('/planner/')
        self.assertContains(response, '<html lang="hi">', html=False)
        self.assertContains(response, 'चरण 1')
        self.assertContains(response, 'फसल चक्र की योजना शुरू करें')
        self.assertNotContains(response, 'Begin crop rotation planning')

        stored_recommendation = CropRecommendation.objects.get(user=self.user)
        self.assertEqual(stored_recommendation.recommended_crop_1, 'Groundnut')
        self.assertEqual(self.readiness.transition_stages[0]['activities'][0], 'Begin crop rotation planning')

    def test_language_switching_across_every_existing_page(self):
        public_pages = {
            '/': {
                'en': 'Organic Farming Assistant',
                'te': 'సేంద్రియ వ్యవసాయ సహాయకుడు',
                'hi': 'जैविक खेती सहायक',
            },
            '/login/': {
                'en': 'Username',
                'te': 'వినియోగదారు పేరు',
                'hi': 'उपयोगकर्ता नाम',
            },
            '/register/': {
                'en': 'Confirm Password',
                'te': 'పాస్‌వర్డ్‌ను నిర్ధారించండి',
                'hi': 'पासवर्ड की पुष्टि करें',
            },
        }
        protected_pages = {
            '/dashboard/': {
                'en': 'Soil Health',
                'te': 'నేల ఆరోగ్యం',
                'hi': 'मिट्टी का स्वास्थ्य',
            },
            '/soil-analysis/': {
                'en': 'Soil Test Form',
                'te': 'నేల పరీక్ష ఫారం',
                'hi': 'मिट्टी जाँच फ़ॉर्म',
            },
            '/readiness/': {
                'en': 'Fertilizer Usage Assessment',
                'te': 'ఎరువుల వినియోగ అంచనా',
                'hi': 'उर्वरक उपयोग का आकलन',
            },
            '/planner/': {
                'en': 'Your Transition Plan',
                'te': 'మీ మార్పు ప్రణాళిక',
                'hi': 'आपकी बदलाव योजना',
            },
            '/recommendations/': {
                'en': 'Recommended Crops',
                'te': 'సిఫార్సు చేసిన పంటలు',
                'hi': 'सुझाई गई फसलें',
            },
        }

        for language in SUPPORTED_LANGUAGES:
            with self.subTest(language=language):
                self.select_language(language, '/')
                for path, phrases in public_pages.items():
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 200, path)
                    self.assertContains(response, f'<html lang="{language}">', html=False)
                    self.assertContains(response, phrases[language])

                self.client.force_login(self.user)
                for path, phrases in protected_pages.items():
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 200, path)
                    self.assertContains(response, f'<html lang="{language}">', html=False)
                    self.assertContains(response, phrases[language])

                self.client.logout()

    def test_language_persists_through_registration_and_login(self):
        self.select_language('te', '/register/')
        registration = self.client.post('/register/', {
            'username': 'newfarmer',
            'email': 'farmer@example.com',
            'password1': 'Strongpass123!',
            'password2': 'Strongpass123!',
        })
        self.assertRedirects(registration, '/login/')
        self.assertTrue(User.objects.filter(username='newfarmer').exists())

        login = self.client.post('/login/', {
            'username': 'newfarmer',
            'password': 'Strongpass123!',
        })
        self.assertRedirects(login, '/dashboard/')
        self.assertContains(self.client.get('/dashboard/'), 'నేల ఆరోగ్యం')
        self.assertEqual(self.client.cookies['preferred_language'].value, 'te')

    def test_validation_messages_are_translated(self):
        self.select_language('te', '/register/')
        response = self.client.post('/register/', {
            'username': 'farmer',
            'email': 'not-an-email',
            'password1': 'Strongpass123!',
            'password2': 'Differentpass123!',
        })
        self.assertContains(response, 'సరైన ఈమెయిల్ చిరునామాను నమోదు చేయండి.')
        self.assertContains(response, 'రెండు పాస్‌వర్డ్‌లు సరిపోలలేదు.')
        self.assertContains(response, 'ఈ వినియోగదారు పేరుతో ఇప్పటికే ఖాతా ఉంది.')

    def test_invalid_fertilizer_choice_is_translated(self):
        self.select_language('hi', '/readiness/')
        self.client.force_login(self.user)
        response = self.client.post('/readiness/', {
            'chemical_fertilizer_usage': 'Unknown',
        })
        self.assertContains(response, 'सही विकल्प चुनें। Unknown उपलब्ध विकल्पों में नहीं है।')

    def test_every_template_translation_key_exists_in_each_catalog(self):
        translations_dir = Path(__file__).resolve().parent / 'translations'
        catalogs = {
            language: json.loads((translations_dir / f'{language}.json').read_text(encoding='utf-8'))
            for language in SUPPORTED_LANGUAGES
        }
        templates_dir = Path(__file__).resolve().parent.parent / 'templates'
        template_keys = set()
        for template in templates_dir.glob('*.html'):
            template_keys.update(re.findall(
                r'{%\\s*tr\\s+"((?:[^"\\\\]|\\\\.)*)"',
                template.read_text(encoding='utf-8'),
            ))

        for language, catalog in catalogs.items():
            self.assertFalse(template_keys - catalog.keys(), f'Missing {language} translations')
