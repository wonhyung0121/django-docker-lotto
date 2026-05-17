from django.contrib import admin
from .models import Ticket, Draw, WinningResult

admin.site.register(Ticket)
admin.site.register(Draw)
admin.site.register(WinningResult)