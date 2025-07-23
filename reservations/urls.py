from django.urls import path
from .views import booking_form_view, booking_confirmation_view
from .views import SignUpView

urlpatterns = [
    path('book/', booking_form_view, name='book'),
    path('confirmation/', booking_confirmation_view, name='confirmation'),
    path('accounts/signup/', SignUpView.as_view(), name='signup'),
]
