from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponseForbidden, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators  import login_required
from django.contrib import messages
import urllib.parse
from .models import User, Product, Category, UserProfile
import random
from django.core.mail import send_mail
import re

@login_required(login_url='login')
def index(request):
    listings = Product.objects.filter(is_sold=False).order_by("-created_at")
    categories = Category.objects.all()
    
    return render(request, "auctions/index.html", {
        "listings": listings,
        "categories": categories
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        # STEP 1: Initial Registration Form Submission
        if "register_step" in request.POST:
            username = request.POST.get("username")
            email = request.POST.get("email", "").lower().strip()
            password = request.POST.get("password")
            confirmation = request.POST.get("confirmation")

            # Validation: Patterns for Students and Staff
            student_pattern = r"^\d{10}@std\.kyu\.ac\.ug$"
            staff_pattern = r"^[a-zA-Z0-9.]+@kyu\.ac\.ug$"
         
            if not (re.match(student_pattern, email) or re.match(staff_pattern, email)):
                return render(request, "auctions/register.html", {
                    "message": "Invalid email. Use 10-digit-ID@std.kyu.ac.ug or name@kyu.ac.ug"
                })

            if password != confirmation:
                return render(request, "auctions/register.html", {"message": "Passwords must match."})

            if User.objects.filter(email=email).exists():
                return render(request, "auctions/register.html", {"message": "Email already registered."})

            if User.objects.filter(username=username).exists():
                return render(request, "auctions/register.html", {
                    "message": "Username already taken. Please choose another."
            })
            # Generate and Send Code
            secret_code = str(random.randint(100000, 999999))
            
            # Temporary storage in Session
            request.session['reg_data'] = {
                'username': username,
                'email': email,
                'password': password,
                'code': secret_code
            }

            send_mail(
                'Kyambogo Market Verification',
                f'Your secret code is: {secret_code}',
                'noreply@kyu.ac.ug',
                [email],
                fail_silently=False,
            )
            return render(request, "auctions/verify.html")

        # STEP 2: Code Verification Submission
        elif "verify_step" in request.POST:
            user_code = request.POST.get("code")
            reg_data = request.session.get('reg_data')

            if not reg_data:
                return redirect("register")

            if user_code == reg_data['code']:
                user = User.objects.create_user(
                    reg_data['username'], 
                    reg_data['email'], 
                    reg_data['password']
                )
                login(request, user)
                del request.session['reg_data'] 
                return HttpResponseRedirect(reverse("index"))
            else:
                return render(request, "auctions/verify.html", {"message": "Invalid code. Check your terminal/email."})

    # It handles the GET request when you first visit /register
    return render(request, "auctions/register.html")

def contact_seller(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    # Clean the number (remove + if it exists)
    clean_number = str(product.whatsapp_number).replace("+", "").replace(" ", "")
    
    message = f"Hi, I am interested in {product.title} at {product.get_location_display()}."
    encoded_message = urllib.parse.quote(message)
    
    whatsapp_url = f"https://wa.me/{clean_number}?text={encoded_message}"
    return redirect(whatsapp_url)

@login_required
def create_listing(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
        
    if not profile.is_seller or not profile.has_paid_fee:
        messages.error(request, "You must upgrade to a Seller Account and pay the initial fee to post items.")
        return redirect("upgrade_account")
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        price = request.POST.get("price")
        location = request.POST.get("location")
        whatsapp = request.POST.get("whatsapp")
        image_file = request.FILES.get("image_url")
        category_id = request.POST.get("category")
        selected_category = get_object_or_404(Category, id=category_id)
        
        # This creates the product in the database tied to the logged-in student
        new_product = Product(
            title=title,
            description=description,
            price=price,
            location=location,
            whatsapp_number=whatsapp,
            image_url=image_file,
            seller=request.user,
            category=selected_category
        )
        new_product.save()
        messages.success(request, "Item posted successfully!")
        return redirect("index")
    
    # Sends the campus spots (Banda, Kyezabu, etc.) to the dropdown in the HTML
    return render(request, "auctions/create.html", {
        "locations": Product.CAMPUS_SPOTS,
        "categories": Category.objects.all()
    })

# The function that displays a specific product's details
def product_details(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    return render(request, "auctions/listing.html", {
        "product": product
    })
    
    
# Existing dashboard view
@login_required
def seller_dashboard(request):
    user_listings = Product.objects.filter(seller=request.user).order_by("-created_at")
    return render(request, "auctions/dashboard.html", {
        "listings": user_listings
    })

# NEW: Mark item as sold
@login_required
def mark_as_sold(request, product_id):
    product = get_object_or_404(Product, pk=product_id, seller=request.user)
    product.is_sold = True
    product.save()
    return redirect("dashboard")

# NEW: Delete listing
@login_required
def delete_listing(request, product_id):
    product = get_object_or_404(Product, pk=product_id, seller=request.user)
    product.delete()
    return redirect("dashboard")

@login_required
def delete_listing(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    
    # CRITICAL CHECK: Is the person trying to delete it actually the seller?
    if product.seller != request.user:
        # If not, send them away (or show 403 Forbidden)
        return HttpResponseForbidden("You cannot delete someone else's item!")
    
    product.delete()
    return redirect("dashboard")

def upgrade_account(request):
    return render(request, "auctions/upgrade.html")

def process_payment(request):
    if request.method == "POST":
        # Logic to "verify" payment
        # For your demo, we'll just automatically approve them
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        profile.is_seller = True
        profile.has_paid_fee = True
        profile.save()
        
        return redirect("dashboard")
    
def category_view(request, category_name):
    # Filter listings by the category name
    category_listings = Product.objects.filter(category__name=category_name, is_sold=False)
    return render(request, "auctions/index.html", {
        "listings": category_listings,
        "categories": Category.objects.all(),
        "current_category": category_name
    })
    
def welcome(request):
    # If they are already logged in, skip the intro and go to the market
    #if request.user.is_authenticated:
    #    return redirect("index")
    return render(request, "auctions/welcome.html")