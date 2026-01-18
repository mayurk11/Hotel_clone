import uuid
from django.core.mail import send_mail
from django.conf import settings
from django.utils.text import slugify


def GenerateRandomToken():
    return str(uuid.uuid4())


def sendEmailToken(email, token):
    subject = "Verify Your Email Address"
    message = f"""Hi, please verify your email account by clicking this link:

http://127.0.0.1:8000/account/verify-account/{token}/
"""
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [email],
        fail_silently=False,
    )


def sendOTPToEmail(email, otp):
    subject = "OTP for account login"
    message = f"Your OTP is {otp}. Do not share it with anyone."

    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [email],
        fail_silently=False
    )


def generateSlug(hotel_name):
    slug = f"{slugify(hotel_name)}-" + str(uuid.uuid4()).split('-')[0]
    if Hotel.objects.filter(hotel_slug = slug).exists():
        return generateSlug(hotel_name)
    return slug