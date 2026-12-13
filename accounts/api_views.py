from django.contrib.auth import authenticate, login
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import CustomUser

class RegisterAPI(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        username = (request.data.get('username') or '').strip()
        password = request.data.get('password') or ''
        email = (request.data.get('email') or '').strip().lower()
        if not username or not password:
            return Response({'detail': 'username and password are required'}, status=status.HTTP_400_BAD_REQUEST)
        if CustomUser.objects.filter(username=username).exists():
            return Response({'detail': 'username already exists'}, status=status.HTTP_400_BAD_REQUEST)
        if email and CustomUser.objects.filter(email=email).exists():
            return Response({'detail': 'email already exists'}, status=status.HTTP_400_BAD_REQUEST)
        # Public API registration is patient-only. Doctor accounts are admin-created.
        user = CustomUser.objects.create_user(username=username, password=password, email=email, role='patient')
        return Response({'id': user.id, 'username': user.username, 'role': user.role}, status=status.HTTP_201_CREATED)

class LoginAPI(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        username = (request.data.get('username') or '').strip()
        password = request.data.get('password') or ''
        user = authenticate(request, username=username, password=password)
        if not user:
            return Response({'detail': 'invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user)
        return Response({'id': user.id, 'username': user.username, 'role': getattr(user, 'role', None)})
