from bookstore.models import Author, Category, Book, Review, Order, OrderItem
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
import random
class Command(BaseCommand):
    def handle(self, *args, **options):
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Review.objects.all().delete()
        Book.objects.all().delete()
        Category.objects.all().delete()
        Author.objects.all().delete()
        User.objects.all().delete()
        
        users = []
        for i in range(3):
            user = User.objects.create_user(
                username=f"user{i}",
                password="pass123"
            )    
            users.append(user)
    
        authors = [Author.objects.create(name=f"Author {i}") for i in range(3)]
        
        categories = [Category.objects.create(name=f"Category {i}") for i in range(4)]
        
        books = []
        for i in range(8):
            book = Book.objects.create(
                title=f"Book {i}",
                author = random.choice(authors),
                price=random.randint(100,500),
                stock=random.randint(5,20)
            )
            book.categories.set(random.sample(categories, 2))
            books.append(book)
            
            
        for i in range(10):
            Review.objects.create(
                book = random.choice(books),
                user=random.choice(users),
                rating=random.randint(1,5),
                comment="Nice Book"
            )
            
        for i in range(3):
            order = Order.objects.create(
                user = random.choice(users),
                status=random.choice([
                    Order.Status.PENDING,
                    Order.Status.CONFIRMED,
                    Order.Status.SHIPPED,
                    Order.Status.DELIVERED,
                ])
            )
            
        for _ in range(3):
            book = random.choice(books)
            OrderItem.objects.create(
                order=order,
                book=book,
                quantity=random.randint(1,3),
                price=book.price
            )