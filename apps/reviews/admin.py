from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ['id', 'reviewer', 'helper', 'rating', 'is_flagged', 'created_at']
    list_filter   = ['rating', 'is_flagged']
    search_fields = ['reviewer__email', 'helper__user__email']
    actions       = ['unflag_reviews']

    def unflag_reviews(self, request, queryset):
        queryset.update(is_flagged=False)
    unflag_reviews.short_description = 'Unflag selected reviews'
