from django.contrib import admin
from .models import HelperProfile, HelperDocument


class HelperDocumentInline(admin.TabularInline):
    model  = HelperDocument
    extra  = 0
    fields = ['doc_type', 'file', 'is_verified']


@admin.register(HelperProfile)
class HelperProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'category', 'nationality', 'verification_status', 'rating', 'is_featured']
    list_filter   = ['category', 'nationality', 'verification_status', 'is_featured']
    search_fields = ['user__first_name', 'user__last_name', 'user__email']
    inlines       = [HelperDocumentInline]
    actions       = ['approve_helpers', 'reject_helpers']

    def approve_helpers(self, request, queryset):
        queryset.update(verification_status='approved')
    approve_helpers.short_description = 'Approve selected helpers'

    def reject_helpers(self, request, queryset):
        queryset.update(verification_status='rejected')
    reject_helpers.short_description = 'Reject selected helpers'
