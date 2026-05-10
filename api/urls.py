from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()

router.register("users", UserViewSet)
router.register("workspaces", WorkspaceViewSet)
router.register("documents", DocumentViewSet)
router.register("comments", CommentViewSet)
router.register("tags", TagViewSet)
router.register("audit-logs", AuditLogViewSet)

urlpatterns = router.urls