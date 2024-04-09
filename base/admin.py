from django.contrib import admin
from django.contrib import admin
from .models import Customer, Lawyer, ChatHistory, MatchmakingDetails

# Register your models here.
admin.site.register(Customer)
admin.site.register(Lawyer)
admin.site.register(ChatHistory)
admin.site.register(MatchmakingDetails)


