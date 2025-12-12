from django.contrib import admin
from .models import Recipe  # <-- IMPORTANT

admin.site.register(Recipe)
