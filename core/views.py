from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from .models import Recipe, Like, Comment
from .forms import RecipeForm
from accounts.models import CustomUser

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            messages.error(request, 'Parollar mos kelmadi!')
            return render(request, 'accounts/register.html')
        
        if len(password1) < 8:
            messages.error(request, 'Parol 8 ta belgidan kam bo\'lmasligi kerak!')
            return render(request, 'accounts/register.html')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Bunday username allaqachon mavjud!')
            return render(request, 'accounts/register.html')
        
        user = CustomUser.objects.create_user(
            username=username,
            password=password1
        )
        user.role = 'client'
        user.save()
        
        login(request, user)
        messages.success(request, f'Xush kelibsiz, {username}!')
        return redirect('home')
    
    return render(request, 'accounts/register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Username yoki parol noto\'g\'ri!')
    
    return render(request, 'accounts/login.html')

def user_logout(request):
    logout(request)
    messages.info(request, 'Tizimdan chiqdingiz.')
    return redirect('home')
