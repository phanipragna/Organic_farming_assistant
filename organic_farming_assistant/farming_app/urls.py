from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('set-language/', views.set_language, name='set_language'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('soil-analysis/', views.soil_analysis, name='soil_analysis'),
    path('readiness/', views.readiness_assessment, name='readiness'),
    path('planner/', views.transition_planner, name='planner'),
    path('recommendations/', views.crop_recommendations, name='recommendations'),
]