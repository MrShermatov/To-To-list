from django.urls import path
from . import views

urlpatterns = [
    # ==================== ASOSIY SAHIFALAR ====================
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # ==================== AUTH ====================
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    # ==================== PROFILE ====================
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/password/', views.password_change, name='password_change'),

    # ==================== TASK CRUD ====================
    path('task/create/', views.task_create, name='task_create'),
    path('task/<int:pk>/', views.task_detail, name='task_detail'),
    path('task/<int:pk>/update/', views.task_update, name='task_update'),
    path('task/<int:pk>/delete/', views.task_delete, name='task_delete'),
    path('task/<int:pk>/toggle/', views.task_toggle, name='task_toggle'),

    # ==================== SUBTASK ====================
    path('task/<int:task_pk>/subtask/create/', views.subtask_create, name='subtask_create'),
    path('subtask/<int:pk>/toggle/', views.subtask_toggle, name='subtask_toggle'),
    path('subtask/<int:pk>/delete/', views.subtask_delete, name='subtask_delete'),

    # ==================== CATEGORY CRUD ====================
    path('category/', views.category_list, name='category_list'),
    path('category/create/', views.category_create, name='category_create'),
    path('category/<int:pk>/update/', views.category_update, name='category_update'),
    path('category/<int:pk>/delete/', views.category_delete, name='category_delete'),

    # ==================== QIDIRUV ====================
    path('search/', views.search, name='search'),

    # ==================== DRAG & DROP (AJAX) ====================
    path('task/reorder/', views.task_reorder, name='task_reorder'),

    # ==================== REMINDER ====================
    path('task/<int:task_pk>/reminder/create/', views.reminder_create, name='reminder_create'),
    path('reminder/<int:pk>/delete/', views.reminder_delete, name='reminder_delete'),

    # ==================== EXPORT ====================
    path('export/csv/', views.export_csv, name='export_csv'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),

    # ==================== THEME ====================
    path('toggle-theme/', views.toggle_theme, name='toggle_theme'),

    # ==================== STATISTICS ====================
    path('statistics/', views.statistics, name='statistics'),
]