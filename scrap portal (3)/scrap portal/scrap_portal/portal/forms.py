from django import forms
from .models import Product, ProductImage
from django.forms import inlineformset_factory

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'description', 'price', 'quantity','phone_number']

ProductImageFormSet = inlineformset_factory(
    Product, ProductImage, 
    fields=['image'], 
    extra=3,  # Number of empty image fields to show
    can_delete=False
)