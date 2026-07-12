from django.db import models
from django.contrib.auth.models import User
import datetime

# Create your models here.
class Product(models.Model):
    product_id = models.CharField(max_length=40)
    product_name = models.CharField(max_length=40)
    product_description = models.CharField(max_length=400)
    product_category = models.CharField(max_length=40)
    product_image = models.ImageField(upload_to='images')
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    def __str__(self):
        return self.product_id


class Contact_Query(models.Model):
    name =  models.CharField(max_length=60)
    email = models.EmailField()
    message = models.CharField(max_length=500)
    date_time = models.DateTimeField(("Date"), default=datetime.datetime.today)

    def __str__(self):
        return self.email
    



class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('delivered', 'Delivered'),
    ]
    PAYMENT_CHOICES = [
        ('cod', 'Cash on Delivery'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cod')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=40)   # snapshot, in case product is deleted later
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"




