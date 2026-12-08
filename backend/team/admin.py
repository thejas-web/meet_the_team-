from django.contrib import admin
from team import models as team_models
from import_export.admin import ImportExportModelAdmin
from core.service import move_file_to_folder

from django.urls import reverse
from filer.fields.file import AdminFileWidget
from filer.models.foldermodels import Folder

# Register your models here.

@admin.register(team_models.TeamSkill)
class TeamSkillAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    list_display = ("id","name")
    search_fields = ("name",)


@admin.register(team_models.Team)
class TeamAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    list_display = ("first_name","last_name","designation","office_location")
    search_fields = ("first_name","last_name","designation","office_location")
    list_filter = ("office_location",)

    def changeform_view(
        self,
        request,
        object_id=None,
        form_url="",
        extra_context=None,
    ):
        team_folder,created = Folder.objects.get_or_create(
            name="team",
            parent=None,
        )

        request.session["filer_last_folder_id"] = team_folder.pk
        request.session.modified = True

        return super().changeform_view(
            request,
            object_id,
            form_url,
            extra_context,
        )


    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if obj.profile_id:
            move_file_to_folder(folder_name="team",filer_file=obj.profile)