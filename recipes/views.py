from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from .models import Recipe, Like, Comment
from .forms import RecipeForm

def home(request):
    latest_recipes = Recipe.objects.all().order_by('-created_at')[:6]
    popular_recipes = Recipe.objects.annotate(like_count=Count('likes')).order_by('-like_count')[:6]
    return render(request, 'recipes/home.html', {
        'latest_recipes': latest_recipes,
        'popular_recipes': popular_recipes,
    })

def recipe_list(request):
    recipes = Recipe.objects.all().annotate(like_count=Count('likes'))
    
    search_query = request.GET.get('search', '')
    if search_query:
        recipes = recipes.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))
    
    sort_by = request.GET.get('sort', 'new')
    if sort_by == 'popular':
        recipes = recipes.order_by('-like_count')
    else:
        recipes = recipes.order_by('-created_at')
    
    return render(request, 'recipes/recipe_list.html', {
        'recipes': recipes,
        'search_query': search_query,
        'sort_by': sort_by,
    })

def recipe_detail(request, id):
    recipe = get_object_or_404(Recipe, id=id)
    user_liked = False
    
    if request.user.is_authenticated:
        user_liked = Like.objects.filter(recipe=recipe, user=request.user).exists()
    
    if request.method == 'POST' and request.user.is_authenticated:
        if 'like' in request.POST:
            like, created = Like.objects.get_or_create(recipe=recipe, user=request.user)
            if not created:
                like.delete()
                messages.info(request, 'Like olib tashlandi')
            else:
                messages.success(request, 'Like qo\'shildi')
            return redirect('recipe_detail', id=recipe.id)
        
        elif 'comment' in request.POST:
            comment_text = request.POST.get('comment_text')
            if comment_text:
                Comment.objects.create(recipe=recipe, user=request.user, text=comment_text)
                messages.success(request, 'Izoh qoldirildi')
                return redirect('recipe_detail', id=recipe.id)
    
    comments = recipe.comments.all().order_by('-created_at')
    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'user_liked': user_liked,
        'comments': comments,
    })

@login_required
def recipe_create(request):
    if not request.user.is_admin_user():
        messages.error(request, 'Faqat adminlar taom qo\'sha oladi!')
        return redirect('recipe_list')
    
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.created_by = request.user
            recipe.save()
            messages.success(request, 'Taom muvaffaqiyatli qo\'shildi!')
            return redirect('recipe_detail', id=recipe.id)
    else:
        form = RecipeForm()
    
    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'title': 'Yangi taom qo\'shish'
    })

@login_required
def recipe_edit(request, id):
    if not request.user.is_admin_user():
        messages.error(request, 'Faqat adminlar taomni tahrirlay oladi!')
        return redirect('recipe_list')
    
    recipe = get_object_or_404(Recipe, id=id)
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, 'Taom tahrirlandi!')
            return redirect('recipe_detail', id=recipe.id)
    else:
        form = RecipeForm(instance=recipe)
    
    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'title': 'Taomni tahrirlash'
    })

@login_required
def recipe_delete(request, id):
    if not request.user.is_admin_user():
        messages.error(request, 'Faqat adminlar taomni o\'chira oladi!')
        return redirect('recipe_list')
    
    recipe = get_object_or_404(Recipe, id=id)
    if request.method == 'POST':
        recipe.delete()
        messages.success(request, 'Taom o\'chirildi!')
        return redirect('recipe_list')
    
    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})

@login_required
def profile(request):
    if not request.user.is_client_user():
        messages.warning(request, 'Profil sahifasi faqat clientlar uchun')
        return redirect('/')
    
    liked_recipes = Recipe.objects.filter(likes__user=request.user)
    comments_count = Comment.objects.filter(user=request.user).count()
    
    return render(request, 'accounts/profile.html', {
        'liked_recipes': liked_recipes,
        'comments_count': comments_count,
    })