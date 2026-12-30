from django.urls import path
from api import views
urlpatterns = [
    path('api/upload/', views.upload_csv),
    path('api/<str:dataset_id>/apply/', views.apply_pandas),
    path('api/<str:dataset_id>/rows/', views.dataset_rows),
    path('api/<str:dataset_id>/dashboard/', views.dashboard),
    path('api/<str:dataset_id>/export/', views.export_csv),
]
