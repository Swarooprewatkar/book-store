from django.urls import path
from . import views


urlpatterns = [
    path('api/books/<int:pk>/',views.BookDetailView.as_view() )
]