from django.contrib import admin
from .models import UserProfile, SoilRecord, ReadinessAssessment, CropRecommendation

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'farm_size', 'state', 'created_at')
    search_fields = ('user__username', 'state')

@admin.register(SoilRecord)
class SoilRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'soil_ph', 'nitrogen', 'phosphorus', 'potassium', 'soil_health_score', 'created_at')
    search_fields = ('user__username',)
    list_filter = ('created_at',)

@admin.register(ReadinessAssessment)
class ReadinessAssessmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'chemical_fertilizer_usage', 'organic_readiness_score', 'created_at')
    search_fields = ('user__username',)
    list_filter = ('chemical_fertilizer_usage', 'created_at')

@admin.register(CropRecommendation)
class CropRecommendationAdmin(admin.ModelAdmin):
    list_display = ('user', 'recommended_crop_1', 'estimated_cost', 'created_at')
    search_fields = ('user__username',)
    list_filter = ('created_at',)