from rest_framework import serializers
from django.db import transaction
from datetime import date
from .models import Author, Category, Book, Review, Order, OrderItem

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['id', 'name', 'bio', 'birth_date']

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'reviewer_name', 'rating', 'comment', 'created_at']
        read_only_fields = ['created_at']

class BookListSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    categories = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field='name'
    )
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'isbn', 'price',
            'author', 'categories',
            'average_rating', 'review_count', 'is_in_stock',
        ]

    def get_average_rating(self, obj):
        val = getattr(obj, 'avg_rating', None)
        return round(float(val), 2) if val is not None else None

    def get_review_count(self, obj):
        return getattr(obj, 'num_reviews', 0)

    def get_is_in_stock(self, obj):
        return obj.stock_quantity > 0


class BookDetailSerializer(BookListSerializer):
    """
    GET /api/books/<id>/
    Extends BookListSerializer and adds published_date, stock_quantity, reviews.
    """
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta(BookListSerializer.Meta):
        fields = BookListSerializer.Meta.fields + [
            'published_date', 'stock_quantity', 'reviews',
        ]

class OrderItemReadSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'book_title', 'quantity', 'unit_price', 'line_total']

    def get_line_total(self, obj):
        return str(round(float(obj.unit_price) * obj.quantity, 2))


class OrderItemWriteSerializer(serializers.Serializer):
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())
    quantity = serializers.IntegerField(min_value=1)


class OrderListSerializer(serializers.ModelSerializer):
    items = OrderItemReadSerializer(many=True, read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer_name', 'customer_email',
            'status', 'total_amount', 'items', 'created_at',
        ]
        read_only_fields = ['order_number', 'created_at', 'updated_at']

    def get_total_amount(self, obj):
        total = sum(
            float(item.unit_price) * item.quantity
            for item in obj.items.all()
        )
        return str(round(total, 2))


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    POST /api/orders/ with nested items.
    Override create()
    """
    items = OrderItemWriteSerializer(many=True, write_only=True)

    class Meta:
        model = Order
        fields = ['customer_name', 'customer_email', 'items']

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("An order must contain at least one item.")
        return items

    def validate(self, attrs):
        for item_data in attrs.get('items', []):
            book = item_data['book']
            qty = item_data['quantity']
            if book.stock_quantity < qty:
                raise serializers.ValidationError(
                    f"Insufficient stock for '{book.title}'. "
                    f"Available: {book.stock_quantity}, requested: {qty}."
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')

        today = date.today().strftime('%Y%m%d')
        last_order = Order.objects.filter(
            order_number__startswith=f'ORD-{today}-'
        ).order_by('-order_number').first()

        if last_order:
            last_seq = int(last_order.order_number.split('-')[-1])
            seq = last_seq + 1
        else:
            seq = 1

        order_number = f"ORD-{today}-{seq:04d}"

        order = Order.objects.create(order_number=order_number, **validated_data)

        for item_data in items_data:
            book = item_data['book']
            quantity = item_data['quantity']
            OrderItem.objects.create(
                order=order,
                book=book,
                quantity=quantity,
                unit_price=book.price, 
            )

        return order

    def to_representation(self, instance):
        return OrderListSerializer(instance, context=self.context).data


class OrderPatchSerializer(serializers.ModelSerializer):
    """PATCH /api/orders/<id>/  only status can be updated."""
    class Meta:
        model = Order
        fields = ['status']



