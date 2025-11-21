from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from .views import home

from django.conf import settings
from django.conf.urls.static import static


def root_redirect(request):
    return redirect("/accounts/login/")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', root_redirect),
    path('home/', home, name='home'),
    path('shop/', include('shop.urls')),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

