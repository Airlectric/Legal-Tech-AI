from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/<str:user_role>/<str:user_identifier>/', views.dashboard, name='dashboard'),

    path('choose-role/', views.choose_role, name='choose_role'),
    path('register/', views.register, name='register'),
    path('register-lawyer/', views.register_lawyer, name='register_lawyer'),
    path('register-customer/', views.register_customer, name='register_customer'),

    path('generate-completion/', views.generate_completion_view, name='generate_completion'),
    path('get-latest-chat-history/', views.get_latest_chat_history, name='get_latest_chat_history'),
    path('get_matched_customers/', views.get_matched_customers, name='get_matched_customers'),
    path('initiate_matchmaking/', views.initiate_matchmaking, name='initiate_matchmaking'),
    
    path('customer-details/<int:customer_id>/<path:prev_url>/', views.customer_details, name='customer_details'),
    path('update-notification-count/', views.update_notification_count, name='update_notification_count'),
    path('lawyer-details/<int:lawyer_id>/', views.lawyer_details, name='lawyer_details'),
    path('delete_individual_chat/', views.delete_individual_chat, name='delete_individual_chat'),
    path('delete_all_chat_history/', views.delete_all_chat_history, name='delete_all_chat_history'),

    path('delete_client/', views.delete_client, name='delete_client'),
    path('delete_all_clients/', views.delete_all_clients, name='delete_all_clients'),
    path('edit_profile/<str:user_role>/<str:user_identifier>/', views.edit_profile, name='edit_profile'),
]