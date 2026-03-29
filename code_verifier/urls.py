
from django.contrib import admin
from django.urls import path , include
from verifier_app.views import OutputModelViewSet, UserGithubDetailsViewSet , homepage
from rest_framework.routers import DefaultRouter


router =DefaultRouter()
router.register(r'outputmodel', OutputModelViewSet, basename='outputmodel')
router.register(r'usergithubdetails', UserGithubDetailsViewSet, basename='usergithubdetails')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('', homepage, name='home'),


]
