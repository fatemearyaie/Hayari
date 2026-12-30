from django.core.cache import cache
from django.db import connection
from django.http import JsonResponse


def health_check(request):
    """Verify PostgreSQL and Redis/cache connectivity for readiness probes."""
    checks = {"database": "ok", "redis": "ok"}
    healthy = True

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        checks["database"] = "error"
        healthy = False

    try:
        cache.set("health:ping", "ok", timeout=5)
        if cache.get("health:ping") != "ok":
            raise RuntimeError("Cache ping mismatch")
    except Exception:
        checks["redis"] = "error"
        healthy = False

    status_code = 200 if healthy else 503
    return JsonResponse(
        {"status": "ok" if healthy else "degraded", "checks": checks},
        status=status_code,
    )
