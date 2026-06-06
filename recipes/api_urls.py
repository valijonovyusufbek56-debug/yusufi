from django.urls import path
from . import api_views

urlpatterns = [
    path('auth/register/', api_views.RegisterView.as_view(), name='api_register'),
    path('auth/login/', api_views.LoginView.as_view(), name='api_login'),
    path('recipes/', api_views.RecipeListCreateView.as_view(), name='api_recipes'),
    path('recipes/<int:id>/', api_views.RecipeDetailView.as_view(), name='api_recipe_detail'),
    path('recipes/<int:id>/like/', api_views.LikeView.as_view(), name='api_like'),
    path('recipes/<int:id>/comment/', api_views.CommentView.as_view(), name='api_comment'),
    path('profile/likes/', api_views.UserLikesView.as_view(), name='api_user_likes'),
]