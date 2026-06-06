from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from django.contrib.auth import authenticate
from .models import Recipe, Like, Comment
from .serializers import RecipeSerializer, UserSerializer, CommentSerializer
from accounts.models import CustomUser

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = CustomUser.objects.create_user(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            user.role = 'client'
            user.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'user': UserSerializer(user).data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'role': user.role
        })

class RecipeListCreateView(generics.ListCreateAPIView):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def perform_create(self, serializer):
        if self.request.user.is_admin_user():
            serializer.save(created_by=self.request.user)
        else:
            return Response({'error': 'Faqat adminlar qo\'sha oladi'}, 
                          status=status.HTTP_403_FORBIDDEN)

class RecipeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
    lookup_field = 'id'
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def perform_update(self, serializer):
        if self.request.user.is_admin_user():
            serializer.save()
        else:
            return Response({'error': 'Faqat adminlar tahrirlay oladi'})

class LikeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, id):
        try:
            recipe = Recipe.objects.get(id=id)
            like, created = Like.objects.get_or_create(
                recipe=recipe, 
                user=request.user
            )
            if not created:
                like.delete()
                return Response({'message': 'Like olib tashlandi'})
            return Response({'message': 'Like qo\'shildi'})
        except Recipe.DoesNotExist:
            return Response({'error': 'Taom topilmadi'}, 
                          status=status.HTTP_404_NOT_FOUND)

class CommentView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, id):
        try:
            recipe = Recipe.objects.get(id=id)
            comment = Comment.objects.create(
                recipe=recipe,
                user=request.user,
                text=request.data.get('text')
            )
            return Response(CommentSerializer(comment).data, 
                          status=status.HTTP_201_CREATED)
        except Recipe.DoesNotExist:
            return Response({'error': 'Taom topilmadi'}, 
                          status=status.HTTP_404_NOT_FOUND)

class UserLikesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        liked_recipes = Recipe.objects.filter(likes__user=request.user)
        serializer = RecipeSerializer(liked_recipes, many=True)
        return Response(serializer.data)