from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import RegistrationForm
from django.contrib import messages
from django.contrib.auth.models import User
from .models import UserProfile, Transaction, FrequentTransfer, Loan, FixedDeposit
from django.http import JsonResponse
from .forms import TransactionForm
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TransactionSerializer
from django.contrib.auth.decorators import permission_required




def index(request):
    """Home page view"""
    return render(request, 'chatbot/home.html')


# User Registration
def register(request):
    """Handle user registration"""
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            # Save user with hashed password
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Create a profile for the new user
            UserProfile.objects.create(user=user)

            messages.success(request, "Account created successfully! Please login.")
            return redirect('login')
    else:
        form = RegistrationForm()

    return render(request, 'chatbot/register.html', {'form': form})


# User Login
def user_login(request):
    """Handle user login"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials. Please try again.")
            return redirect('login')

    return render(request, 'chatbot/login.html')


# User Logout
def user_logout(request):
    """Handle user logout"""
    logout(request)
    return redirect('home')


# Dashboard with User-Specific Data
@login_required
def dashboard(request):
    """Dashboard view displaying user data"""
    user = request.user

    # Fetch user profile and data (use get_object_or_404 for better error handling)
    user_profile = UserProfile.objects.filter(user=user).first()

    if user_profile is None:
        messages.warning(request, "No profile found for your account. Please update your profile.")
        user_profile = UserProfile.objects.create(user=user)

    current_balance = user_profile.current_balance if user_profile else 0

    # Fetch transactions, frequent transfers, loans, and fixed deposits
    transactions = Transaction.objects.filter(user=user).order_by('-date')[:5]
    frequent_transfers = FrequentTransfer.objects.filter(user=user)
    loans = Loan.objects.filter(user=user)
    fixed_deposits = FixedDeposit.objects.filter(user=user)

    context = {
        'user': user,
        'current_balance': current_balance,
        'transactions': transactions,
        'frequent_transfers': frequent_transfers,
        'loans': loans,
        'fixed_deposits': fixed_deposits,
    }
    return render(request, 'chatbot/dashboard.html', context)


# Chat View (If this is to start a chat session or chatbot functionality)
def start_chat(request):
    """Render chat interface"""
    # Here, you can pass some dynamic context if needed, e.g., user data
    if request.user.is_authenticated:
        user_profile = UserProfile.objects.filter(user=request.user).first()
        context = {
            'user': request.user,
            'user_balance': user_profile.current_balance if user_profile else 0,
        }
        return render(request, 'chatbot/chat.html', context)

    # If not logged in, redirect to login page
    messages.info(request, "Please log in to start chatting.")
    return redirect('login')

@login_required
def get_user_data(request):
    user = request.user
    user_profile = UserProfile.objects.get(user=user)

    data = {
        'username': user.username,
        'current_balance': user_profile.current_balance if user_profile else 0
    }

    return JsonResponse(data)

def add_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user  # Associate with the logged-in user
            transaction.save()
            return redirect('dashboard')  # Redirect to the dashboard after saving
    else:
        form = TransactionForm()
    return render(request, 'add_transaction.html', {'form': form})

class TransactionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = TransactionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)  # Automatically associate with the logged-in user
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



# Example of a view that only allows users with 'can_view_transactions' permission to see transactions
@permission_required('banking_bot.can_view_transactions', raise_exception=True)
def view_transactions(request):
    """
    View to return all transactions of the logged-in user if the user has the correct permission.
    """
    try:
        transactions = Transaction.objects.filter(user=request.user)
        transactions_list = list(transactions.values())  # Convert queryset to list of dictionaries
        return JsonResponse({'transactions': transactions_list})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)