from django.urls import path
from . import views
urlpatterns=[
    path('', views.resume),
    path('resume/',views.resume),
    path('chatbot/',views.chatbot)
]