from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static  # <-- include must be imported

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('tutor.urls')),  # This needs include to work
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
