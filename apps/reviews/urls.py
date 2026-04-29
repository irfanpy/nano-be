from django.urls import path
from .views import (
    CreateReviewView, HelperReviewListView,
    FamilyReviewListView, ReviewResponseView, FlagReviewView,
)

urlpatterns = [
    path('',                      CreateReviewView.as_view(),      name='review-create'),
    path('helper/<uuid:id>/',     HelperReviewListView.as_view(),  name='helper-reviews'),
    path('family/<uuid:id>/',     FamilyReviewListView.as_view(),  name='family-reviews'),
    path('<uuid:id>/response/',   ReviewResponseView.as_view(),    name='review-response'),
    path('<uuid:id>/flag/',       FlagReviewView.as_view(),        name='review-flag'),
]
