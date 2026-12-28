from rest_framework import serializers


class ResourceSerializer(serializers.Serializer):
    path = serializers.CharField(read_only=True)
    name = serializers.CharField(read_only=True)
    type = serializers.CharField(read_only=True)
    size = serializers.IntegerField(read_only=True, allow_null=True)

    def to_representation(self, instance):
        data = super().to_representation(instance)

        if instance.type == "DIRECTORY":
            data.pop("size", None)

        return data
