
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from Hayari.health import health_check

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('api/v1/users/', include('Users.urls.v1.users_urls')),
    path('api/v1/funds/', include('Funds.urls.v1.funds_urls')),
    path('api/v1/ads/', include('Ads.urls.v1.ads_urls')),
    path('api/v1/notifications/', include('Notification.urls.v1.notification_urls')),
    path('api/v1/lottery/', include('Lottery.urls.v1.lottery_urls'))
]
