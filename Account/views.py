from django.shortcuts import render, redirect
from .models import HotelUser, HotelVender , Hotel , Ameneties ,Hotel_images
from django.db.models import Q
from django.contrib import messages
from .utils import GenerateRandomToken, sendEmailToken, sendOTPToEmail
from django.http import HttpResponse
from django.contrib.auth import authenticate, login ,logout
import random
from django.contrib.auth.decorators import login_required 
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages


# ===================== USER LOGIN =====================
def login_page(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        hotel_user = HotelUser.objects.filter(email=email)

        if not hotel_user.exists():
            messages.warning(request, "No Account Found.")
            return redirect('/account/login/')

        if not hotel_user[0].is_verified:
            messages.warning(request, "Account not verified")
            return redirect('/account/login/')

        user = authenticate(username=hotel_user[0].username, password=password)

        if user:
            messages.success(request, "Login Success")
            login(request, user)
            return redirect('/account/login/')

        messages.warning(request, "Invalid credentials")
        return redirect('/account/login/')

    return render(request, 'login.html')


# ===================== USER REGISTER =====================
def register(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number')

        hotel_user = HotelUser.objects.filter(
            Q(email=email) | Q(phone_number=phone_number)
        )

        if hotel_user.exists():
            messages.warning(request, "Account exists with Email or Phone Number.")
            return redirect('/account/register/')

        hotel_user = HotelUser.objects.create(
            username=phone_number,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone_number=phone_number,
            email_token=GenerateRandomToken()
        )
        hotel_user.set_password(password)
        hotel_user.save()

        sendEmailToken(email, hotel_user.email_token)

        messages.success(request, "An email sent to your Email")
        return redirect('/account/register/')

    return render(request, 'register.html')


# ===================== EMAIL VERIFICATION (FIXED) =====================
def verify_email_token(request, token):
    # Check customer first
    user = HotelUser.objects.filter(email_token=token).first()

    # If not found, check vendor
    if not user:
        user = HotelVender.objects.filter(email_token=token).first()

    if not user:
        return HttpResponse("Invalid or Expired Token")

    user.is_verified = True
    user.email_token = None  # IMPORTANT: invalidate token
    user.save()

    messages.success(request, "Email verified successfully")
    return redirect('/account/login/')


# ===================== OTP LOGIN =====================
def send_otp(request, email):
    hotel_user = HotelUser.objects.filter(email=email)

    if not hotel_user.exists():
        messages.warning(request, "No Account Found.")
        return redirect('/account/login/')

    otp = random.randint(1000, 9999)
    hotel_user.update(otp=otp)

    sendOTPToEmail(email, otp)

    return redirect(f'/account/verify_otp/{email}/')


def verify_otp(request, email):
    if request.method == "POST":
        otp = request.POST.get('otp')
        hotel_user = HotelUser.objects.get(email=email)

        if str(otp) == str(hotel_user.otp):
            messages.success(request, "Login Success")
            login(request, hotel_user)
            return redirect('/account/login/')

        messages.warning(request, "Wrong OTP")
        return redirect(f'/account/verify_otp/{email}/')

    return render(request, 'verify_otp.html')


# ===================== VENDOR LOGIN =====================
def login_vendor(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        vendor = HotelVender.objects.filter(email=email)

        if not vendor.exists():
            messages.warning(request, "No Account Found.")
            return redirect('/account/login-vendor/')

        if not vendor[0].is_verified:
            messages.warning(request, "Account not verified")
            return redirect('/account/login-vendor/')

        user = authenticate(username=vendor[0].username, password=password)

        if user:
            login(request, user)
            return redirect('/account/dashboard/')

        messages.warning(request, "Invalid credentials")
        return redirect('/account/login-vendor/')

    return render(request, 'vendor/login_vendor.html')


# ===================== VENDOR REGISTER =====================
def register_vendor(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        business_name = request.POST.get('business_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number')

        vendor = HotelVender.objects.filter(
            Q(email=email) | Q(phone_number=phone_number)
        )

        if vendor.exists():
            messages.warning(request, "Vendor already exists with Email or Phone Number.")
            return redirect('/account/register-vendor/')

        vendor = HotelVender.objects.create(
            username=phone_number,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone_number=phone_number,
            business_name=business_name,
            email_token=GenerateRandomToken()
        )
        vendor.set_password(password)
        vendor.save()

        sendEmailToken(email, vendor.email_token)

        messages.success(request, "Vendor registered. Verification email sent.")
        return redirect('/account/login-vendor/')

    return render(request, 'vendor/register_vendor.html')


@login_required(login_url='login-vendor/')
def dashboard(request):
    context = {'hotels': Hotel.objects.filter(hotel_owner=request.user) }
    return render(request , "vendor/vendor_dashboard.html", context)



@login_required(login_url='login-vendor/')
def add_hotel(request):
    if request.method =="POST":
        hotel_name =request.POST.get('hotel_name')
        hotel_description =request.POST.get('hotel_description')
        ameneties =request.POST.getlist('ameneties')
        hotel_price =request.POST.get('hotel_price')
        hotel_offer_price =request.POST.get('hotel_offer_price')
        hotel_location =request.POST.get('hotel_location')
        # hotel_slug = generateSlug(hotel_name)
        
        hotel_vender = HotelVender.objects.get(id=request.user.id)

        hotel_obj = Hotel.objects.create(
            hotel_name=hotel_name,
            hotel_price=hotel_price,
            hotel_offer_price=hotel_offer_price,
            hotel_location=hotel_location,
            hotel_owner=hotel_vender
        )

        
        for ameneti in ameneties:
            ameneti =  Ameneties.objects.get(id = ameneti)
            hotel_obj.ameneties.add(ameneti)
            hotel_obj.save()
        
        
        messages.success(request, "Hotel Created.")
        return redirect('/account/add_hotel/')

    ameneties = Ameneties.objects.all()
        
    return render(request , "vendor/add_hotel.html" , context= {'ameneties' : ameneties, })



@login_required(login_url='login_vendor')
def upload_images(request, slug):
    hotel_obj = Hotel.objects.get(hotel_slug = slug)
    if request.method == "POST":
        image = request.FILES['image']
        print(image)
        Hotel_images.objects.create(
        hotel = hotel_obj,
        image = image
        )
        return HttpResponseRedirect(request.path_info)
     
    return render(request, 'vendor/upload_images.html', context = {'images' : hotel_obj.hotel_images.all()})

@login_required(login_url='login_vendor')
def delete_image(request, id):

    hotel_image = Hotel_images.objects.get(id = id)
    hotel_image.delete()
    messages.success(request, "Hotel Image deleted")
    return redirect('/account/dashboard/')


@login_required(login_url='login_vendor')
def edit_hotel(request, slug):
    hotel_obj = Hotel.objects.get(hotel_slug = slug)
    if request.user.id != hotel_obj.hotel_owner.id:
        return HttpResponse("You are not authorized")

    if request.method == "POST":
        hotel_name = request.POST.get('hotel_name')
        hotel_description = request.POST.get('hotel_description')
        hotel_price= request.POST.get('hotel_price')
        hotel_offer_price= request.POST.get('hotel_offer_price')
        hotel_location= request.POST.get('hotel_location')
        hotel_obj.hotel_name  = hotel_name
        hotel_obj.hotel_description  = hotel_description
        hotel_obj.hotel_price  = hotel_price
        hotel_obj.hotel_offer_price  = hotel_offer_price
        hotel_obj.hotel_location  = hotel_location
        hotel_obj.save()
        messages.success(request, "Hotel Details Updated")

        return HttpResponseRedirect(request.path_info)
     
    ameneties = Ameneties.objects.all()
    return render(request, 'vendor/edit_hotel.html', context = {'hotel' : hotel_obj, 'ameneties' : ameneties})


def logout_view(request):
    logout(request)
    return redirect('/account/login/')