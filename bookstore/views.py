from rest_framework import generics, viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import connection
from django.db.models import Avg, Count, Prefetch

from .models import Author, Category, Book, Review, Order, OrderItem
from .serializers import (
    BookListSerializer,
    BookDetailSerializer,
    OrderListSerializer,
    OrderCreateSerializer,
    OrderPatchSerializer,
)

#Task 2: Book List

class BookListView(generics.ListAPIView):
    """
    GET /api/books/
    Returns paginated list of books with nested author, category names,
    average rating, review count, and stock status.

    Filtering supported via query params:
      ?category=<slug>
      ?min_price=<val>
      ?max_price=<val>
      ?in_stock=true
    """
    serializer_class = BookListSerializer

    def get_queryset(self):
        qs = Book.objects.select_related('author') \
                         .prefetch_related('categories') \
                         .annotate(
                             avg_rating=Avg('reviews__rating'),
                             num_reviews=Count('reviews')
                         )

        params = self.request.query_params

        category_slug = params.get('category')
        if category_slug:
            qs = qs.filter(categories__slug=category_slug)

        min_price = params.get('min_price')
        if min_price:
            qs = qs.filter(price__gte=min_price)

        max_price = params.get('max_price')
        if max_price:
            qs = qs.filter(price__lte=max_price)

        in_stock = params.get('in_stock')
        if in_stock and in_stock.lower() == 'true':
            qs = qs.filter(stock_quantity__gt=0)

        return qs.filter(is_active=True)


# Task 3: Book Detail

class BookDetailView(generics.RetrieveAPIView):
    """
    GET /api/books/<id>/
    Returns full book details including nested reviews.
    Uses prefetch_related to avoid N+1.
    """
    serializer_class = BookDetailSerializer

    def get_queryset(self):
        return Book.objects.select_related('author') \
                           .prefetch_related(
                               'categories',
                               Prefetch('reviews', queryset=Review.objects.order_by('-created_at'))
                           ) \
                           .annotate(
                               avg_rating=Avg('reviews__rating'),
                               num_reviews=Count('reviews')
                           )


# Task 4: Order CRUD

class OrderViewSet(viewsets.ModelViewSet):
    """
    GET    /api/orders/    
    POST   /api/orders/    create order with nested items
    GET    /api/orders/<id>/  
    PATCH  /api/orders/<id>/   update status only
    DELETE disabled
    """
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_queryset(self):
        return Order.objects.select_related() \
                            .prefetch_related(
                                Prefetch(
                                    'items',
                                    queryset=OrderItem.objects.select_related('book')
                                )
                            )

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        if self.action == 'partial_update':
            return OrderPatchSerializer
        return OrderListSerializer

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)
    
# ─── Task 5: Author Sales Report (Raw SQL) ───────────────────────────────────

class AuthorSalesReportView(APIView):
    """
    GET /api/reports/author-sales/
    Joins: Author → Book → OrderItem → Order
    Only counts confirmed/shipped/delivered orders.
    Orders results by total_revenue DESC.
    """

    def get(self, request):
        sql = """
            SELECT
                a.id            AS author_id,
                a.name          AS author_name,
                COALESCE(SUM(oi.quantity), 0)                  AS total_books_sold,
                COALESCE(SUM(oi.quantity * oi.unit_price), 0)  AS total_revenue,
                COUNT(DISTINCT o.id)                           AS unique_orders
            FROM bookstore_author a
            LEFT JOIN bookstore_book b
                ON b.author_id = a.id
            LEFT JOIN bookstore_orderitem oi
                ON oi.book_id = b.id
            LEFT JOIN bookstore_order o
                ON o.id = oi.order_id
               AND o.status IN ('confirmed', 'shipped', 'delivered')
            GROUP BY a.id, a.name
            ORDER BY total_revenue DESC
        """

        with connection.cursor() as cursor:
            cursor.execute(sql)
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()

        results = []
        for row in rows:
            record = dict(zip(columns, row))
            record['total_books_sold'] = int(record['total_books_sold'])
            record['total_revenue'] = str(round(float(record['total_revenue']), 2))
            record['unique_orders'] = int(record['unique_orders'])
            results.append(record)

        return Response(results, status=status.HTTP_200_OK)
