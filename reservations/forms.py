from django import forms
from .models import Reservation
from tables.models import Table

from datetime import datetime, timedelta

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['email', 'table', 'date', 'time', 'guests']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optional: Only show available tables
        self.fields['table'].queryset = Table.objects.filter(is_available=True)

    def clean(self):
        cleaned_data = super().clean()
        table = cleaned_data.get('table')
        date = cleaned_data.get('date')
        time = cleaned_data.get('time')
        if table and date and time:
            # Check for 30-minute window conflict
            from .models import Reservation
            window_start = (datetime.combine(date, time) - timedelta(minutes=30)).time()
            window_end = (datetime.combine(date, time) + timedelta(minutes=30)).time()
            conflicts = Reservation.objects.filter(
                table=table,
                date=date,
                time__gte=window_start,
                time__lte=window_end
            )
            # Exclude self in case of update
            if self.instance.pk:
                conflicts = conflicts.exclude(pk=self.instance.pk)
            if conflicts.exists():
                raise forms.ValidationError("This table is not available within 30 minutes of the selected time.")
        return cleaned_data
