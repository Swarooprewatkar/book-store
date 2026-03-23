import os
import django

# Set Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookstore_project.settings")

# Setup Django
django.setup()
from bookstore.models import Author, Category, Book, Review, Order, OrderItem
from django.core.management.base import BaseCommand
from django.db import transaction
from decimal import Decimal
from datetime import date

class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Review.objects.all().delete()
        Book.objects.all().delete()
        Category.objects.all().delete()
        Author.objects.all().delete()
    
        author1 = Author.objects.create(
            name='Author 1',
            bio='aev vsr vsn ves',
            birth_date=date(1975, 3, 14),
        )
        author2 = Author.objects.create(
            name='Author 2',
            bio='fae sbs agrw aa',
            birth_date=date(1974, 11, 5),
        )
        author3 = Author.objects.create(
            name='Author 3',
            bio='svn gn fgasb d',
            birth_date=date(1967, 7, 22),
        )
        
        cat_web = Category.objects.create(
            name='Web Development',
            slug='web-development',
            description='vferg fwew',
        )
        cat_python = Category.objects.create(
            name='Python',
            slug='python',
            description='Python vfvb vfs',
        )
        cat_devops = Category.objects.create(
            name='DevOps',
            slug='devops',
            description='Devops vsvh vv',
        )
        cat_api = Category.objects.create(
            name='API Design',
            slug='api-design',
            description='cacvv vfbv svc',
        )
        
        book1 = Book.objects.create(
            title='Book1',
            isbn='9781735467221',
            price=Decimal('39.99'),
            published_date=date(2023, 1, 15),
            stock_quantity=42,
            is_active=True,
            author=author1,
        )
        book1.categories.set([cat_web, cat_python])

        book2 = Book.objects.create(
            title='Book2',
            isbn='9781735467207',
            price=Decimal('29.99'),
            published_date=date(2022, 6, 1),
            stock_quantity=30,
            is_active=True,
            author=author1,
        )
        book2.categories.set([cat_web, cat_python])

        book3 = Book.objects.create(
            title='Book3',
            isbn='9781735467214',
            price=Decimal('34.99'),
            published_date=date(2022, 9, 10),
            stock_quantity=25,
            is_active=True,
            author=author1,
        )
        book3.categories.set([cat_web, cat_api])

        book4 = Book.objects.create(
            title='Book4',
            isbn='9780692915721',
            price=Decimal('44.95'),
            published_date=date(2021, 3, 15),
            stock_quantity=18,
            is_active=True,
            author=author2,
        )
        book4.categories.set([cat_web, cat_python])

        book5 = Book.objects.create(
            title='Book5',
            isbn='9781492056355',
            price=Decimal('59.99'),
            published_date=date(2022, 4, 1),
            stock_quantity=50,
            is_active=True,
            author=author3,
        )
        book5.categories.set([cat_python])

        book6 = Book.objects.create(
            title='Book6',
            isbn='9781449310504',
            price=Decimal('32.50'),
            published_date=date(2011, 10, 25),
            stock_quantity=10,
            is_active=True,
            author=author2,
        )
        book6.categories.set([cat_api])

        book7 = Book.objects.create(
            title='Book7',
            isbn='9780998146430',
            price=Decimal('24.99'),
            published_date=date(2021, 8, 20),
            stock_quantity=0,  # out of stock
            is_active=True,
            author=author1,
        )
        book7.categories.set([cat_web, cat_python])

        book8 = Book.objects.create(
            title='Book8',
            isbn='9781775093305',
            price=Decimal('27.95'),
            published_date=date(2017, 10, 31),
            stock_quantity=35,
            is_active=True,
            author=author3,
        )
        book8.categories.set([cat_python])
            
        reviews_data = [
            (book1, 'Swaroop', 5, 'Excellent book.'),
            (book1, 'Jay', 4, 'Great content.'),
            (book1, 'Supraja', 5, 'Good book.'),
            (book2, 'Kaushik', 5, 'Perfect.'),
            (book2, 'Pranay', 4, 'Good book overall.'),
            (book3, 'Mrunal', 5, 'Best.'),
            (book4, 'Tejas', 4, 'A must read.'),
            (book5, 'Kumar', 5, 'Masterpiece'),
            (book5, 'Shivam', 4, 'Not for beginners.'),
            (book6, 'Chinmey', 3, 'Good.'),
        ]

        for book, reviewer, rating, comment in reviews_data:
            Review.objects.create(
                book=book,
                reviewer_name=reviewer,
                rating=rating,
                comment=comment,
            )
        
        order1 = Order.objects.create(
            order_number='ORD-0001',
            customer_name='Swaroop Rewatkar',
            customer_email='swaroop@example.com',
            status='delivered',
        )
        OrderItem.objects.create(order=order1, book=book1, quantity=2, unit_price=book1.price)
        OrderItem.objects.create(order=order1, book=book5, quantity=1, unit_price=book5.price)

        order2 = Order.objects.create(
            order_number='ORD-0002',
            customer_name='Kumar Kolhe',
            customer_email='kumar@example.com',
            status='confirmed',
        )
        OrderItem.objects.create(order=order2, book=book2, quantity=1, unit_price=book2.price)
        OrderItem.objects.create(order=order2, book=book3, quantity=1, unit_price=book3.price)
        OrderItem.objects.create(order=order2, book=book4, quantity=1, unit_price=book4.price)

        order3 = Order.objects.create(
            order_number='ORD-0003',
            customer_name='Shivam Nikam',
            customer_email='shivam@example.com',
            status='pending',
        )
        OrderItem.objects.create(order=order3, book=book6, quantity=1, unit_price=book6.price)
        OrderItem.objects.create(order=order3, book=book8, quantity=2, unit_price=book8.price)