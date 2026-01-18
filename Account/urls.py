from django.urls import path
from Account import views

urlpatterns = [
    path('login/', views.login_page, name='login_page'),
    path('register/', views.register, name='register'),
    path('send_otp/<str:email>/', views.send_otp, name='send_otp'),
    path('verify_otp/<str:email>/', views.verify_otp, name='verify_otp'),
    
    path('login-vendor/' , views.login_vendor, name='login_vendor'),
    path('register-vendor/' , views.register_vendor, name='register_vendor'),
    path('dashboard/', views.dashboard ,  name='dashboard'),
    path('add_hotel/', views.add_hotel ,  name='add_hotel'),
    
    path('upload-images/<slug:slug>/', views.upload_images, name='upload_images'),


    path('delete_image/<id>/' , views.delete_image , name="delete_image"),

    path('edit-hotel/<slug>/', views.edit_hotel , name="edit_hotel"),
    
    path('logout/' , views.logout_view , name="logout_view"),
    
    
    
    path('verify-account/<str:token>/', views.verify_email_token, name='verify_email_token'),
]
