from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('information/', views.information_list, name='information_list'),
    path('information/create/', views.information_create, name='information_create'),
    path('information/<int:pk>/', views.information_detail, name='information_detail'),
    path('information/<int:pk>/edit/', views.information_edit, name='information_edit'),
    path('information/<int:pk>/delete/', views.information_delete, name='information_delete'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:pk>/', views.category_detail, name='category_detail'),
    path('login/', views.user_login, name='user_login'),
    path('signup/', views.user_signup, name='user_signup'),
    path('logout/', views.user_logout, name='user_logout'),
]

