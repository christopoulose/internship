from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('events/', views.event_list, name='events'),
    path('events/<int:event_id>/', views.event_detail, name='event_detail'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/add-event/', views.add_event, name='add_event'),
    path('admin-dashboard/edit/<int:event_id>/', views.edit_event, name='edit_event'),
    path('admin-dashboard/delete/<int:event_id>/', views.delete_event, name='delete_event'),
    path('events/book/<int:event_id>/', views.book_event, name='book_event'),
    path('my-registrations/', views.my_registrations, name='my_registrations'),
    path('admin-dashboard/registrations/', views.admin_registrations, name='admin_registrations'),

    

    

]
