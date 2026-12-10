from rest_framework import serializers
from team.models import TeamSkill,Team
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from filer.models import File, Folder
from filer.models import Image as FilerImage, Folder

def get_full_url(request,file_obj):
    if file_obj:
        return request.build_absolute_uri(file_obj.url)
    return None


class SkillSerializer(serializers.ModelSerializer):

    class Meta:
        model = TeamSkill
        fields = ["name"]


class TeamSerializer(serializers.ModelSerializer):

    skills = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")
    years = serializers.SerializerMethodField()
    profile_url = serializers.SerializerMethodField()

    joining_date = serializers.DateField(format="%b %Y", read_only=True)

    class Meta:
        model = Team
        fields = "__all__"


    def get_profile_url(self,obj):
        return get_full_url(self.context.get("request"),obj.profile)


    def get_years(self,obj):
        if not obj.joining_date:
            return None
        
        current_date = timezone.localdate()

        difference = relativedelta(current_date, obj.joining_date)

        if difference.days > 0 or difference.months > 0:
            return f"{difference.years} +"
        return difference.years



class TeamCreateSerializer(serializers.ModelSerializer):
    skills = serializers.PrimaryKeyRelatedField(queryset=TeamSkill.objects.filter(is_published=True), many=True, required=False)
    profile = serializers.FileField(required = False)

    class Meta:
        model = Team
        fields = "__all__"
        read_only_fields = ["created_at","updated_at","is_published"]

    def validate_profile(self,value):
        allowed_extensions = (".png", ".jpg", ".jpeg", ".webp")

        if not value.name.lower().endswith(allowed_extensions):
            raise serializers.ValidationError({"error":"Invalid file format provided"})
        return value

    def validate(self, attrs):
        lookup_fields = ["first_name","last_name","email","designation","office_location"]

        for field in lookup_fields:
            value = attrs.get(field)
            if value.strip().isdigit():
                raise serializers.ValidationError({"error":f"{field} submitted only contains digits."})
            
        return attrs

    def create(self, validated_data):
        profile = validated_data.pop("profile",None)

        if profile is not None:
            folder,created = Folder.objects.get_or_create(name="team", parent=None)
            file = FilerImage.objects.create(folder=folder,
                                             file=profile,
                                             original_filename=profile.name,
                                            )
            validated_data["profile"] = file

        return super().create(validated_data)


