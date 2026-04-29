from django.urls import path
from .views import (
    BookingListCreateView, BookingDetailView,
    BookingStatusUpdateView, ContractSignView, VisaStatusUpdateView,
)

urlpatterns = [
    path('',                        BookingListCreateView.as_view(),  name='booking-list'),
    path('<uuid:id>/',              BookingDetailView.as_view(),      name='booking-detail'),
    path('<uuid:id>/status/',       BookingStatusUpdateView.as_view(), name='booking-status'),
    path('<uuid:id>/contract/sign/', ContractSignView.as_view(),      name='booking-sign'),
    path('<uuid:id>/visa/',         VisaStatusUpdateView.as_view(),   name='booking-visa'),
]
