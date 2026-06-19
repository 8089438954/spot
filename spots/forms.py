from django import forms
from django.contrib.auth.forms import UserCreationForm

# Import ALL of our models right here at the top!
from .models import User, FoodSpot, SpotMedia, Comment

# 1. The User Registration Form
class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'is_vlogger')

# 2. The Add Food Spot Form
class FoodSpotForm(forms.ModelForm):
    class Meta:
        model = FoodSpot
        fields = ['name', 'description', 'rating', 'latitude', 'longitude']
        # This tells Django to hide these two fields from the screen
        widgets = {
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }
# 3. The Photo Upload Form
class SpotMediaForm(forms.ModelForm):
    class Meta:
        model = SpotMedia
        fields = ['image']

# 4. The Comment Form
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['rating', 'text'] # Added rating here
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Leave a review or comment...'}),
            'rating': forms.Select(choices=[(5, '⭐⭐⭐⭐⭐ (5/5)'), (4, '⭐⭐⭐⭐ (4/5)'), (3, '⭐⭐⭐ (3/5)'), (2, '⭐⭐ (2/5)'), (1, '⭐ (1/5)')], attrs={'style': 'width: 100%; padding: 10px; margin-bottom: 10px; border-radius: 4px;'})
        }