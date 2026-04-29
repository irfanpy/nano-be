from django.urls import path
from .views import (
    HelperListView, FeaturedHelperListView, HelperDetailView,
    MyHelperProfileView, UploadAvatarView, UploadDocumentView,
    AdminHelperVerifyView,
)

urlpatterns = [
    path('',                    HelperListView.as_view(),         name='helper-list'),
    path('featured/',           FeaturedHelperListView.as_view(), name='helper-featured'),
    path('me/',                 MyHelperProfileView.as_view(),    name='helper-me'),
    path('me/avatar/',          UploadAvatarView.as_view(),       name='helper-avatar'),
    path('me/documents/',       UploadDocumentView.as_view(),     name='helper-documents'),
    path('<uuid:id>/',          HelperDetailView.as_view(),       name='helper-detail'),
    path('<uuid:id>/verify/',   AdminHelperVerifyView.as_view(),  name='helper-verify'),
]
