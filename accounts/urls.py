
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html'
        ),
        name='login'
    ),
    path('register/', views.register, name='register'),

    path('upload/', views.upload_document, name='upload_document'),

    path('my-documents/', views.my_documents, name='my_documents'),

    path(
        'document/<int:document_id>/view/',
        views.view_document,
        name='view_document'
    ),

    path(
        'document/<int:document_id>/download/',
        views.download_document,
        name='download_document'
    ),

    path(
        'document/<int:document_id>/share/',
        views.share_document,
        name='share_document'
    ),

    path(
        'document/<int:document_id>/revoke/<int:user_id>/',
        views.revoke_access,
        name='revoke_access'
    ),
    path(
    'shared-with-me/',
    views.shared_with_me,
    name='shared_with_me'
),

]
