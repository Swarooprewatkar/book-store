from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookListView, BookDetailView, OrderViewSet, AuthorSalesReportView

router = DefaultRouter()
router.register(r'orders', OrderViewSet, basename='order')

urlpatterns = [
    # Task 2:
    path('books/', BookListView.as_view(), name='book-list'),

    # Task 3: Book detail with nested reviews
    path('books/<int:pk>/', BookDetailView.as_view(), name='book-detail'),

    # Task 5: Author sales report (raw SQL)
    path('reports/author-sales/', AuthorSalesReportView.as_view(), name='author-sales-report'),

    # Task 4: Orders CRUD (GET, POST, PATCH)
    path('', include(router.urls)),
]