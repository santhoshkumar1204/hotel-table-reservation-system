from django.contrib import admin
from .models import Reservation

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'email', 'table', 'date', 'time', 'guests')
    list_filter = ('date', 'table')
    search_fields = ('user__username', 'email')
