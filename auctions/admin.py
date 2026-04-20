from django.contrib import admin
from .models import Product, Category, UserProfile, User

# Register your models here.
# Simple registration
admin.site.register(Category)
admin.site.register(UserProfile)
admin.site.register(User)

# Optional: Enhanced registration for better visibility
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "category", "seller", "location", "is_sold")
    list_filter = ("category", "location", "is_sold")
    search_fields = ("title", "description")

admin.site.register(Product, ProductAdmin)
