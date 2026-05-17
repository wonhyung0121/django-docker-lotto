from django.urls import path
from . import views

app_name = 'lotto'

urlpatterns = [
    path('', views.home, name='home'),
    path('buy/', views.buy_ticket, name='buy_ticket'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('check/', views.check_result, name='check_result'),

    path('manager/', views.admin_dashboard, name='admin_dashboard'),
    path('manager/draw/', views.draw_lotto, name='draw_lotto'),
    path('manager/winners/', views.winners, name='winners'),
]