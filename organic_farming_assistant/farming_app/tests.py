from django.test import TestCase
from django.contrib.auth.models import User
from .models import UserProfile, SoilRecord, ReadinessAssessment, CropRecommendation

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