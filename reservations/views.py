from django.shortcuts import render
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.forms import UserCreationForm
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy

from .forms import ReservationForm
from .models import Reservation
from django.contrib.auth.decorators import login_required

# Create your views here.

class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'


@login_required
def booking_form_view(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save(commit=False)
            table = reservation.table
            # Check guests <= table.capacity
            if reservation.guests > table.capacity:
                form.add_error('guests', f"This table seats up to {table.capacity} guests.")
            else:
                reservation.user = request.user
                reservation.save()
                # Store reservation id in session for confirmation page
                request.session['last_reservation_id'] = reservation.id
                return redirect('confirmation')
    else:
        form = ReservationForm()
    return render(request, 'reservations/booking_form.html', {'form': form})


@login_required
def booking_confirmation_view(request):
    reservation = None
    reservation_id = request.session.get('last_reservation_id')
    if reservation_id:
        try:
            reservation = Reservation.objects.get(id=reservation_id, user=request.user)
        except Reservation.DoesNotExist:
            reservation = None
    user_reservations = Reservation.objects.filter(user=request.user).order_by('-date', '-time')
    return render(request, 'reservations/booking_confirm.html', {
        'reservation': reservation,
        'user_reservations': user_reservations
    })
