from django.db import transaction, IntegrityError
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Workspace, WorkspaceMember, Document
from .serializers import WorkspaceSerializer, WorkspaceMemberSerializer

from .models import *
from .serializers import *


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class WorkspaceViewSet(viewsets.ModelViewSet):
    queryset = Workspace.objects.all().select_related("owner")
    serializer_class = WorkspaceSerializer

    def create(self, request, *args, **kwargs):
        with transaction.atomic():
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            workspace = serializer.save()

            WorkspaceMember.objects.create(
                workspace=workspace,
                user=workspace.owner,
                role=WorkspaceMember.Role.ADMIN,
            )

        return Response(
            self.get_serializer(workspace).data,
            status=status.HTTP_201_CREATED,
        )
    
    # def create(self, request, *args, **kwargs):
    #     with transaction.atomic():
    #         serializer = self.get_serializer(data=request.data)
    #         serializer.is_valid(raise_exception=True)

    #         workspace = serializer.save()

    #         raise Exception("Forced failure for rollback demo")

    #         WorkspaceMember.objects.create(
    #             workspace=workspace,
    #             user=workspace.owner,
    #             role=WorkspaceMember.Role.ADMIN,
    #         )

    @action(detail=True, methods=["get", "post"])
    def members(self, request, pk=None):
        workspace = self.get_object()

        if request.method == "GET":
            members = WorkspaceMember.objects.filter(
                workspace=workspace
            ).select_related("user")

            serializer = WorkspaceMemberSerializer(members, many=True)
            return Response(serializer.data)

        if request.method == "POST":
            data = request.data.copy()
            data["workspace"] = str(workspace.id)

            serializer = WorkspaceMemberSerializer(data=data)
            serializer.is_valid(raise_exception=True)

            try:
                member = serializer.save()
            except IntegrityError:
                return Response(
                    {"detail": "User is already a member of this workspace."},
                    status=status.HTTP_409_CONFLICT,
                )

            return Response(
                WorkspaceMemberSerializer(member).data,
                status=status.HTTP_201_CREATED,
            )

    @action(detail=True, methods=["get"])
    def summary(self, request, pk=None):
        workspace = self.get_object()

        member_count = workspace.members.count()
        document_count = workspace.documents.count()
        comment_count = (
            Document.objects.filter(workspace=workspace)
            .aggregate(total=Count("comments"))
        )["total"] or 0

        return Response({
            "workspace_id": str(workspace.id),
            "member_count": member_count,
            "document_count": document_count,
            "comment_count": comment_count,
        })

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all().select_related(
        "workspace",
        "created_by",
    )
    serializer_class = DocumentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        workspace = self.request.query_params.get("workspace")
        status_value = self.request.query_params.get("status")
        tag = self.request.query_params.get("tag")
        search = self.request.query_params.get("search")

        if workspace:
            queryset = queryset.filter(workspace_id=workspace)

        if status_value:
            queryset = queryset.filter(status=status_value)

        if tag:
            queryset = queryset.filter(tags__name=tag)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search)
            )

        return queryset.distinct()

    def perform_create(self, serializer):
        with transaction.atomic():
            document = serializer.save()

            version_number = document.versions.count() + 1

            DocumentVersion.objects.create(
                document=document,
                content=document.content,
                version_number=version_number,
                saved_by=document.created_by,
            )

    def perform_update(self, serializer):
        with transaction.atomic():
            document = serializer.save()

            version_number = document.versions.count() + 1

            DocumentVersion.objects.create(
                document=document,
                content=document.content,
                version_number=version_number,
                saved_by=document.created_by,
            )

    @action(detail=True, methods=["get"])
    def versions(self, request, pk=None):
        document = self.get_object()

        versions = document.versions.all().order_by("version_number")

        serializer = DocumentVersionSerializer(
            versions,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        document = self.get_object()

        version_count = document.versions.count()
        comment_count = document.comments.count()

        contributors = (
            document.versions
            .values_list("saved_by_id", flat=True)
            .distinct()
        )

        contributor_count = len([c for c in contributors if c])

        return Response({
            "document_id": str(document.id),
            "version_count": version_count,
            "comment_count": comment_count,
            "contributor_count": contributor_count,
        })

    @action(detail=True, methods=["post"])
    def tags(self, request, pk=None):
        document = self.get_object()

        tag_names = request.data.get("tags", [])

        created_tags = []

        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(name=name)
            tag.documents.add(document)
            created_tags.append(tag.name)

        return Response({
            "document_id": str(document.id),
            "tags": created_tags,
        })
    
class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().select_related("document", "author")
    serializer_class = CommentSerializer


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all().select_related("actor")
    serializer_class = AuditLogSerializer