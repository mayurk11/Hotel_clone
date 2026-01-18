from typing import Iterable
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import uuid




class HotelUser(User):
    profile_picture = models.ImageField(upload_to="profile")
    phone_number =  models.CharField(unique = True , max_length= 100)
    email_token = models.CharField(max_length = 100 ,null = True , blank=True)
    otp = models.CharField(max_length = 10 , null = True , blank = True)
    is_verified = models.BooleanField(default = False)

    class Meta:
        db_table = "hotel_user"


class HotelVender(User):
    phone_number =  models.CharField(unique = True, max_length= 100)
    business_name = models.CharField(max_length = 100)
    profile_picture = models.ImageField(upload_to="profile")
    email_token = models.CharField(max_length = 100 ,null = True , blank=True)
    otp = models.CharField(max_length = 10 , null = True , blank = True)
    is_verified = models.BooleanField(default = False)
    class Meta:
        db_table = "hotel_vendor"
    
    
    
class Ameneties(models.Model):
    name = models.CharField(max_length=1000)
    icon = models.ImageField(upload_to='hotels')
    
    def __str__(self):
        return self.name
    
class Hotel(models.Model):
    hotel_name = models.CharField(max_length=100)
    hotel_description = models.TextField()
    hotel_slug = models.SlugField(max_length=1000, unique=True, blank=True)
    hotel_owner = models.ForeignKey(
        "HotelVender",
        on_delete=models.CASCADE,
        related_name="hotels"
    )
    ameneties = models.ManyToManyField("Ameneties")
    hotel_price = models.FloatField()
    hotel_offer_price = models.FloatField()
    hotel_location = models.TextField()
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.hotel_slug:
            self.hotel_slug = (
                slugify(self.hotel_name) + "-" + str(uuid.uuid4())[:8]
            )
        super().save(*args, **kwargs)


class Hotel_images(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="hotel_images"
    )
    image = models.ImageField(upload_to="hotels")

    
class HotelManager(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete = models.CASCADE , related_name = "hotel_managers")
    manager_name = models.CharField(max_length = 100)
    manager_contact = models.CharField(max_length = 100)




class HotelBooking(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete = models.CASCADE , related_name="bookings" )
    booking_user = models.ForeignKey(HotelUser, on_delete = models.CASCADE , )
    booking_start_date = models.DateField()
    booking_end_date = models.DateField()
    price = models.FloatField()