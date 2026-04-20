from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings


class User(AbstractUser):
    hall_of_residence = models.CharField(max_length=50, blank=True)
    
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_seller = models.BooleanField(default=False)
    has_paid_fee = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} - {'Seller' if self.is_seller else 'Buyer'}"

class Category(models.Model):
    name = models.CharField(max_length=64)
    def __str__(self):
        return self.name

class Product(models.Model):
    CAMPUS_SPOTS = [
        ('GOOD_SHEPHERD', 'Good Shepherd'),
        ('NORTH', 'North Hall'),
        ('ESTATE', 'Upper Estate'),
        ('JUSSY', 'Jussy Hostel'),
        ('PRO', 'Sports Pro'),
        ('KULUBYA', 'Kulubya Hall'),
        ('MANDELA', 'Mandela Hall'),
    ]
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="products"
        )
    title = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    location = models.CharField(max_length=20, choices=CAMPUS_SPOTS)
    whatsapp_number = models.CharField(
        max_length=15,
        help_text="Enter number starting with +256")
    image_url = models.ImageField(upload_to='products/', blank=True, null=True)
    is_sold = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.location}"
    