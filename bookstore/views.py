from rest_framework.generics import RetrieveAPIView
from .models import Book
from .serializers import BookDetailSerializer
from django.db.models import Avg,Count
# Create your views here.

class BookDetailView(RetrieveAPIView):
    queryset = Book.objects.select_related('author').prefetch_related(
        'categories',
        'reviews__user'
    ).annotate(
        avg_rating=Avg('reviews__rating'),
        review_count=Count('reviews')
    )
    serializer_class = BookDetailSerializer
