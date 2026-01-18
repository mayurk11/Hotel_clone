from django.contrib import admin

# Register your models here.
from .models import *

admin.site.register(HotelUser)
admin.site.register(HotelVender)

admin.site.register(Ameneties)
admin.site.register(Hotel)