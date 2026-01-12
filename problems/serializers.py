# problems/serializers.py
from rest_framework import serializers
from .models import CustomUser, Problem, TestCase, Solution


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user data"""
    problems_solved_count = serializers.IntegerField(
        source='get_problems_solved_count', 
        read_only=True
    )
    accuracy = serializers.FloatField(
        source='get_accuracy', 
        read_only=True
    )
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'email', 'full_name', 
            'date_of_birth', 'date_joined', 
            'problems_solved_count', 'accuracy'
        ]
        extra_kwargs = {
            'password': {'write_only': True}
        }


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'full_name', 'password', 'password_confirm']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            full_name=validated_data.get('full_name', ''),
            password=validated_data['password']
        )
        return user


class TestCaseSerializer(serializers.ModelSerializer):
    """Serializer for test cases"""
    class Meta:
        model = TestCase
        fields = ['id', 'input_data', 'expected_output', 'is_sample']


class ProblemListSerializer(serializers.ModelSerializer):
    """Serializer for problem list (minimal data)"""
    acceptance_rate = serializers.FloatField(
        source='get_acceptance_rate', 
        read_only=True
    )
    total_submissions = serializers.IntegerField(
        source='solutions.count', 
        read_only=True
    )
    
    class Meta:
        model = Problem
        fields = [
            'id', 'name', 'code', 'difficulty', 
            'acceptance_rate', 'total_submissions'
        ]


class ProblemDetailSerializer(serializers.ModelSerializer):
    """Serializer for detailed problem view"""
    sample_test_cases = serializers.SerializerMethodField()
    acceptance_rate = serializers.FloatField(
        source='get_acceptance_rate', 
        read_only=True
    )
    total_submissions = serializers.IntegerField(
        source='solutions.count', 
        read_only=True
    )
    
    class Meta:
        model = Problem
        fields = [
            'id', 'name', 'code', 'statement', 'difficulty',
            'time_limit', 'memory_limit', 'sample_test_cases',
            'acceptance_rate', 'total_submissions', 'created_at'
        ]
    
    def get_sample_test_cases(self, obj):
        """Return only sample test cases (visible to users)"""
        sample_cases = obj.test_cases.filter(is_sample=True)
        return TestCaseSerializer(sample_cases, many=True).data


class SubmissionSerializer(serializers.ModelSerializer):
    """Serializer for code submissions"""
    problem_name = serializers.CharField(source='problem.name', read_only=True)
    problem_code = serializers.CharField(source='problem.code', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Solution
        fields = [
            'id', 'problem', 'problem_name', 'problem_code',
            'user', 'username', 'code', 'language', 'verdict',
            'runtime', 'memory_used', 'submitted_at',
            'test_cases_passed', 'total_test_cases', 'error_message'
        ]
        read_only_fields = [
            'verdict', 'runtime', 'memory_used', 'submitted_at',
            'test_cases_passed', 'total_test_cases', 'error_message'
        ]


class SubmissionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new submissions"""
    class Meta:
        model = Solution
        fields = ['problem', 'code', 'language']
    
    def create(self, validated_data):
        # Add user from request context
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class LeaderboardSerializer(serializers.ModelSerializer):
    """Serializer for leaderboard data"""
    problems_solved = serializers.IntegerField(
        source='get_problems_solved_count'
    )
    accuracy = serializers.FloatField(source='get_accuracy')
    total_submissions = serializers.IntegerField(
        source='submissions.count'
    )
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'full_name', 
            'problems_solved', 'accuracy', 'total_submissions'
        ]


class DashboardSerializer(serializers.ModelSerializer):
    """Serializer for user dashboard"""
    problems_solved = serializers.IntegerField(
        source='get_problems_solved_count'
    )
    accuracy = serializers.FloatField(source='get_accuracy')
    total_submissions = serializers.IntegerField(
        source='submissions.count'
    )
    recent_submissions = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'email', 'full_name',
            'problems_solved', 'accuracy', 'total_submissions',
            'recent_submissions', 'date_joined'
        ]
    
    def get_recent_submissions(self, obj):
        """Get last 10 submissions"""
        recent = obj.submissions.all()[:10]
        return SubmissionSerializer(recent, many=True).data