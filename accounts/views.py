from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .models import CustomUser

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if not username:
            messages.error(request, 'Username kiritishingiz kerak!')
            return render(request, 'accounts/register.html')
        
        if password1 != password2:
            messages.error(request, 'Parollar mos kelmadi!')
            return render(request, 'accounts/register.html')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, f'"{username}" nomli user allaqachon mavjud!')
            return render(request, 'accounts/register.html')
        
        try:
            user = CustomUser.objects.create_user(
                username=username,
                password=password1
            )
            user.role = 'client'
            user.save()
            
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {username}!')
            return redirect('home')
        except Exception as e:
            messages.error(request, f'Xatolik: {str(e)}')
            return render(request, 'accounts/register.html')
    
    return render(request, 'accounts/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Username va parolni kiriting!')
            return render(request, 'accounts/login.html')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {username}!')
            
            if user.is_admin_user():
                return redirect('recipe_list')
            else:
                return redirect('home')
        else:
            messages.error(request, 'Username yoki parol noto\'g\'ri!')
    
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'Tizimdan chiqdingiz.')
    return redirect('home')