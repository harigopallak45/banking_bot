from django.urls import path
from banking_bot.urls import path
from . import views
from .views import add_transaction,TransactionAPIView



urlpatterns = [
    path('', views.index, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('start-chat/', views.start_chat, name='start_chat'),
    path('get_user_data/', views.get_user_data, name='get_user_data'),
    path('add-transaction/', add_transaction, name='add_transaction'),
    path('api/transactions/', TransactionAPIView.as_view(), name='transaction_api'),
    path('transactions/', views.view_transactions, name='view_transactions'),

]