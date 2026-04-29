from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display  = ['id', 'family', 'helper', 'status', 'visa_status', 'monthly_rate', 'start_date']
    list_filter   = ['status', 'visa_status', 'category']
    search_fields = ['family__email', 'helper__user__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'contract_signed_at']
