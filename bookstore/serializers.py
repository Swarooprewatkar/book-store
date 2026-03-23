from rest_framework import serializers
from .models import Book, Author, Category, Review, Order, OrderItem
from django.db.models import Avg, Count

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['id','name']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','name']

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    
    class Meta:
        model=Review
        fields = ['id','user','rating','comment','created_at']

class BookListSerializer(serializers.ModelSerializer):
    author = AuthorSerializer()
    categories = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field='name'
    )
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    
    class Meta():
        model = Book
        field = [
            'id',
            'title',
            'price',
            'author',
            'categories',
            'average_rating',
            'review_count',
            'is_in_stock'
        ]
    def get_average_rating(self, obj):
        return obj.avg_rating
    
    def get_review_count(self, obj):
        return obj.review_count
    
    def get_is_in_stock(self, obj):
        return obj.stock > 0

class BookDetailSerializer(serializers.ModelSerializer):
    reviews = ReviewSerializer(many=True)
    
    class Meta(BookListSerializer.Meta):
        fields = BookListSerializer.Meta.fields + [
            'stock',
            'review'
        ]
        


