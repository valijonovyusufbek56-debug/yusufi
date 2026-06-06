from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as accounts_views
from recipes import views as recipes_views
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', recipes_views.home, name='home'),
    path('recipes/', recipes_views.recipe_list, name='recipe_list'),
    path('recipes/<int:id>/', recipes_views.recipe_detail, name='recipe_detail'),
    path('recipes/add/', recipes_views.recipe_create, name='recipe_create'),
    path('recipes/edit/<int:id>/', recipes_views.recipe_edit, name='recipe_edit'),
    path('recipes/delete/<int:id>/', recipes_views.recipe_delete, name='recipe_delete'),
    path('profile/', recipes_views.profile, name='profile'),
    path('register/', accounts_views.register_view, name='register'),
    path('login/', accounts_views.login_view, name='login'),
    path('logout/', accounts_views.logout_view, name='logout'),
    path('api/', include('recipes.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)