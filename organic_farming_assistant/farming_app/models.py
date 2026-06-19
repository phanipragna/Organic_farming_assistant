from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    farm_size = models.FloatField(default=0, help_text="Farm size in acres")
    state = models.CharField(max_length=50, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class SoilRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='soil_records')
    soil_ph = models.FloatField(help_text="Soil pH (0-14)")
    nitrogen = models.FloatField(help_text="Nitrogen content (mg/kg)")
    phosphorus = models.FloatField(help_text="Phosphorus content (mg/kg)")
    potassium = models.FloatField(help_text="Potassium content (mg/kg)")
    organic_carbon = models.FloatField(help_text="Organic carbon (%)")
    soil_health_score = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Soil Record - {self.user.username}"

class ReadinessAssessment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='readiness_assessments')
    soil_record = models.ForeignKey(SoilRecord, on_delete=models.CASCADE)
    chemical_fertilizer_usage = models.CharField(
        max_length=20,
        choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')],
        default='Medium'
    )
    organic_readiness_score = models.FloatField(default=0)
    transition_stages = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Readiness Assessment - {self.user.username}"

class CropRecommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='crop_recommendations')
    soil_record = models.ForeignKey(SoilRecord, on_delete=models.CASCADE)
    recommended_crop_1 = models.CharField(max_length=100, default="")
    confidence_1 = models.FloatField(default=0)
    recommended_crop_2 = models.CharField(max_length=100, default="")
    confidence_2 = models.FloatField(default=0)
    recommended_crop_3 = models.CharField(max_length=100, default="")
    confidence_3 = models.FloatField(default=0)
    estimated_cost = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Crop Recommendation - {self.user.username}"