# problems/views.py
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, login, logout
from django.db.models import Count, Q
from .models import Problem, Solution, CustomUser
from .serializers import (
    ProblemListSerializer, ProblemDetailSerializer,
    SubmissionSerializer, SubmissionCreateSerializer,
    UserRegistrationSerializer, UserSerializer,
    LeaderboardSerializer, DashboardSerializer
)
from .executor import CodeExecutor

# Authentication Views
class UserRegistrationView(APIView):
    """API endpoint for user registration"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'User registered successfully',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(APIView):
    """API endpoint for user login"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({
                'error': 'Please provide both username and password'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=username, password=password)
        
        if user is not None:
            login(request, user)
            return Response({
                'message': 'Login successful',
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'error': 'Invalid credentials'
        }, status=status.HTTP_401_UNAUTHORIZED)


class UserLogoutView(APIView):
    """API endpoint for user logout"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        logout(request)
        return Response({
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)


# Problem Views
class ProblemListView(generics.ListAPIView):
    """API endpoint to list all problems"""
    queryset = Problem.objects.all()
    serializer_class = ProblemListSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = Problem.objects.all()
        
        # Filter by difficulty
        difficulty = self.request.query_params.get('difficulty', None)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty.upper())
        
        # Search by name or code
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        
        return queryset


class ProblemDetailView(generics.RetrieveAPIView):
    """API endpoint to get single problem details"""
    queryset = Problem.objects.all()
    serializer_class = ProblemDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = 'id'


# Submission Views
class SubmissionCreateView(APIView):
    """API endpoint to submit code"""
    permission_classes = [AllowAny]  # Temporary for testing
    
    def post(self, request):
        executor = CodeExecutor()
        
        # Manually create submission for testing
        problem_id = request.data.get('problem')
        code = request.data.get('code')
        language = request.data.get('language')
        
        if not problem_id or not code or not language:
            return Response({
                'error': 'Missing required fields: problem, code, language'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            problem = Problem.objects.get(id=problem_id)
            
            # Get or create a test user (temporary)
            user, _ = CustomUser.objects.get_or_create(
                username='testuser',
                defaults={'email': 'test@test.com'}
            )
            
            # Create submission
            submission = Solution.objects.create(
                problem=problem,
                user=user,
                code=code,
                language=language,
                verdict='PENDING'
            )
            
            # Get test cases
            test_cases = problem.test_cases.all()
            
            if not test_cases.exists():
                submission.verdict = 'CE'
                submission.error_message = 'No test cases available'
                submission.save()
                return Response({
                    'error': 'No test cases available'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Execute code
            executor = CodeExecutor()
            result = executor.execute_code(
                code=code,
                language=language,
                test_cases=test_cases,
                time_limit=problem.time_limit,
                memory_limit=problem.memory_limit
            )
            
            # Update submission
            submission.verdict = result['verdict']
            submission.runtime = result.get('runtime', 0)
            submission.test_cases_passed = result.get('test_cases_passed', 0)
            submission.total_test_cases = result.get('total_test_cases', 0)
            submission.error_message = result.get('error', None)
            submission.save()
            
            executor.cleanup()
            
            return Response({
                'message': 'Code executed',
                'submission': SubmissionSerializer(submission).data
            }, status=status.HTTP_201_CREATED)
            
        except Problem.DoesNotExist:
            return Response({'error': 'Problem not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SubmissionListView(generics.ListAPIView):
    """API endpoint to list user's submissions"""
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Get submissions for current user
        user = self.request.user
        queryset = Solution.objects.filter(user=user)
        
        # Filter by problem
        problem_id = self.request.query_params.get('problem', None)
        if problem_id:
            queryset = queryset.filter(problem_id=problem_id)
        
        # Filter by verdict
        verdict = self.request.query_params.get('verdict', None)
        if verdict:
            queryset = queryset.filter(verdict=verdict.upper())
        
        return queryset.order_by('-submitted_at')


class SubmissionDetailView(generics.RetrieveAPIView):
    """API endpoint to get single submission details"""
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Users can only see their own submissions
        return Solution.objects.filter(user=self.request.user)


# Dashboard and Leaderboard Views
class DashboardView(APIView):
    """API endpoint for user dashboard"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        serializer = DashboardSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class LeaderboardView(generics.ListAPIView):
    """API endpoint for leaderboard"""
    serializer_class = LeaderboardSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        # Get users ordered by problems solved
        return CustomUser.objects.annotate(
            solved_count=Count('problems_solved')
        ).order_by('-solved_count', 'username')[:100]


# Health check endpoint
class HealthCheckView(APIView):
    """Simple health check endpoint"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        return Response({
            'status': 'healthy',
            'message': 'OJ Backend API is running'
        }, status=status.HTTP_200_OK)