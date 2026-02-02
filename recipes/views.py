from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Recipe, Ingredient

def index(request):
    search_query = request.GET.get('search')
    if search_query:
        recipes = Recipe.objects.filter(title__icontains=search_query).order_by('-created_at')
    else:
        recipes = Recipe.objects.all().order_by('-created_at')[:9]
    return render(request, 'recipes/index.html', {'recipes': recipes})

def detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    ingredients = recipe.recipe_ingredients.all()
    return render(request, 'recipes/detail.html', {
        'recipe': recipe,
        'ingredients': ingredients
    })

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful.")
            return redirect('recipes:index')
        messages.error(request, "Unsuccessful registration. Invalid information.")
    else:
        form = UserCreationForm()
    return render(request, 'recipes/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f"You are now logged in as {username}.")
                return redirect('recipes:dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'recipes/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('recipes:index')

@login_required
def dashboard(request):
    if request.user.is_staff:
        # Admin sees everything
        recipes = Recipe.objects.all().order_by('-created_at')
        section_title = "Admin Dashboard - All Recipes"
    else:
        # Regular user sees only their recipes
        recipes = Recipe.objects.filter(author=request.user).order_by('-created_at')
        section_title = "User Dashboard - My Recipes"
    
    return render(request, 'recipes/dashboard.html', {
        'recipes': recipes,
        'section_title': section_title
    })

@login_required
def create_recipe(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        instructions = request.POST.get('instructions')
        prep_time = request.POST.get('prep_time')
        cook_time = request.POST.get('cook_time')
        servings = request.POST.get('servings')
        
        recipe = Recipe.objects.create(
            author=request.user,
            title=title,
            description=description,
            instructions=instructions,
            prep_time=prep_time,
            cook_time=cook_time,
            servings=servings
        )
        
        # Simple ingredient handling (could be improved with formsets)
        ingredient_names = request.POST.getlist('ingredient_name')
        ingredient_quantities = request.POST.getlist('ingredient_quantity')
        ingredient_units = request.POST.getlist('ingredient_unit')
        
        for name, qty, unit in zip(ingredient_names, ingredient_quantities, ingredient_units):
            if name.strip():
                Ingredient.objects.create(
                    recipe=recipe,
                    name=name,
                    quantity=qty,
                    unit=unit
                )
        
        messages.success(request, "Recipe created successfully!")
        return redirect('recipes:dashboard')
        
    return render(request, 'recipes/recipe_form.html')