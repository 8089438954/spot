from django.shortcuts import render
from .models import FoodSpot

def home_feed(request):
    # Grab the 'q' parameter from the URL (e.g., /?q=pizza)
    search_query = request.GET.get('q', '')
    
    if search_query:
        # The Q object lets us search for the word in the Name OR the Description!
        # The 'icontains' means "case-insensitive match"
        spots = FoodSpot.objects.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        ).order_by('-created_at')
    else:
        # If no search, just get everything
        spots = FoodSpot.objects.all().order_by('-created_at')

    # We send 'search_query' back to the HTML so we can leave their typed words in the search box
    return render(request, 'spots/index.html', {'spots': spots, 'search_query': search_query})

from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import CustomUserCreationForm
# (Keep your existing FoodSpot import and home_feed view up here)

def register(request):
    # If they hit the Submit button (POST request)
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Automatically log them in after signing up
            return redirect('home') # Send them back to the map!
    
    # If they are just visiting the page for the first time (GET request)
    else:
        form = CustomUserCreationForm()
        
    return render(request, 'spots/register.html', {'form': form})


from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required # <-- Add this import
from .models import FoodSpot
from .forms import CustomUserCreationForm, FoodSpotForm # <-- Import your new form

# ... (Keep your home_feed and register views here) ...

# The @login_required tag acts like a bouncer. 
# If a logged-out user tries to visit this URL, it kicks them to the login page.
@login_required
def add_spot(request):
    if request.method == 'POST':
        form = FoodSpotForm(request.POST)
        if form.is_valid():
            # Commit=False tells Django to prepare the save, but wait a second
            new_spot = form.save(commit=False)
            # Automatically set the creator to whoever is logged in right now
            new_spot.creator = request.user
            # Now save it for real
            new_spot.save()
            return redirect('home') # Send them back to the map
    else:
        form = FoodSpotForm()

    return render(request, 'spots/add_spot.html', {'form': form})

from django.shortcuts import render, redirect, get_object_or_404 # <-- Add get_object_or_404
# ... other imports ...

# ... your existing views ...

def spot_detail(request, spot_id):
    # Go find the spot, or return a safe 404 error if it doesn't exist
    spot = get_object_or_404(FoodSpot, id=spot_id)
    
    return render(request, 'spots/spot_detail.html', {'spot': spot})

# Add Comment and CommentForm to your imports at the top
from .models import FoodSpot, Comment
from .forms import CustomUserCreationForm, FoodSpotForm, SpotMediaForm, CommentForm
from .models import FoodSpot, Comment, Like # <-- Add Like here!
def spot_detail(request, spot_id):
    spot = get_object_or_404(FoodSpot, id=spot_id)
    
    # NEW: Check if the logged-in user has already liked this spot
    is_liked = False
    if request.user.is_authenticated:
        # Check the database to see if a like exists for this user and this spot
        is_liked = spot.likes.filter(user=request.user).exists()
    
    # ... (Keep your photo upload and comment form logic exactly the same) ...
        
    return render(request, 'spots/spot_detail.html', {
        'spot': spot, 
        'form': form, 
        'comment_form': comment_form,
        'is_liked': is_liked # <-- Make sure to pass this to the HTML!
    })


@login_required
def add_comment(request, spot_id):
    spot = get_object_or_404(FoodSpot, id=spot_id)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.spot = spot
            new_comment.user = request.user
            new_comment.save()
            
            # --- THE DYNAMIC MATH ---
            # Grab every comment attached to this spot
            all_comments = spot.comments.all()
            if all_comments.exists():
                # Add up all the stars and divide by the number of comments
                total_stars = sum([c.rating for c in all_comments])
                new_average = total_stars / all_comments.count()
                
                # Update the spot's official rating and save it
                spot.rating = round(new_average, 1)
                spot.save()
            
    return redirect('spot_detail', spot_id=spot.id)

@login_required
def toggle_like(request, spot_id):
    spot = get_object_or_404(FoodSpot, id=spot_id)
    
    # get_or_create checks if it exists. If not, it creates it!
    # 'created' will be True if it just made a new like, or False if it already existed.
    like, created = Like.objects.get_or_create(user=request.user, spot=spot)
    
    if not created:
        # If it wasn't just created, it means they already liked it. 
        # So, we delete the like (un-like).
        like.delete()
        
    # Bounce them right back to the detail page
    return redirect('spot_detail', spot_id=spot.id)

from .models import FoodSpot, Comment, Like, User # <-- Add User here!

def user_profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    user_spots = FoodSpot.objects.filter(creator=profile_user).order_by('-created_at')
    
    # NEW: Check if the logged-in user is following this profile
    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
    
    return render(request, 'spots/user_profile.html', {
        'profile_user': profile_user,
        'user_spots': user_spots,
        'is_following': is_following # Pass this to the HTML!
    })
from django.db.models import Q

from .models import FoodSpot, Comment, Like, User, Follow # <-- Add Follow here

@login_required
def toggle_follow(request, username):
    target_user = get_object_or_404(User, username=username)
    
    # You shouldn't be able to follow yourself!
    if request.user != target_user:
        follow, created = Follow.objects.get_or_create(follower=request.user, following=target_user)
        
        if not created:
            # If they were already following, clicking the button unfollows them
            follow.delete()
            
    return redirect('user_profile', username=username)