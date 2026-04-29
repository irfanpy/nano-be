import django_filters
from .models import HelperProfile


class HelperFilter(django_filters.FilterSet):
    min_rate   = django_filters.NumberFilter(field_name='monthly_rate', lookup_expr='gte')
    max_rate   = django_filters.NumberFilter(field_name='monthly_rate', lookup_expr='lte')
    min_rating = django_filters.NumberFilter(field_name='rating',       lookup_expr='gte')

    class Meta:
        model   = HelperProfile
        fields  = ['category', 'nationality', 'is_available', 'verification_status',
                   'is_featured', 'min_rate', 'max_rate', 'min_rating']
