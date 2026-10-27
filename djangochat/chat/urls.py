from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('conversations/start/', views.start_conversation, name='start_conversation'),
    path(
        'conversations/<int:conversation_id>/',
        views.direct_conversation,
        name='direct_conversation',
    ),
    path(
        'conversations/send/',
        views.send_direct_message,
        name='send_direct_message',
    ),
    path(
        'conversations/<int:conversation_id>/messages/',
        views.get_direct_messages,
        name='get_direct_messages',
    ),
    path('checkview/', views.checkview, name='checkview'),
    path('send/', views.send, name='send'),
    path('getMessages/<str:room>/', views.getMessages, name='getMessages'),
    path('<str:room>/', views.room, name='room'),
]