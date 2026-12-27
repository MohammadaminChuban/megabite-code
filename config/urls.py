from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView

from apps.diagnosis import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    path("diagnose/", views.diagnose_page, name="diagnose_page"),
    path("api/symptoms/", views.symptom_search, name="symptom_search"),
    path("api/categories/", views.categories, name="categories"),
    path("api/category-symptoms/", views.category_symptoms, name="category_symptoms"),
    path("api/diagnose/", views.diagnose, name="diagnose"),
    path("api/compare/", views.compare, name="compare"),
    path("api/score/", views.score, name="score"),
]