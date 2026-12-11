from rest_framework import serializers


class RegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3,
                                     max_length=150,
                                     error_messages={
                                         "blank": "Имя пользователя должно состоять из символов",
                                         "required": "Заполните имя пользователя",
                                         "min_length": "Слишком короткое имя пользователя (минимум {min_length} символов)",
                                         "max_length": "Слишком длинное имя пользователя (максимум {max_length} символов)"}
                                     )
    password = serializers.CharField(min_length=6,
                                     max_length=128,
                                     write_only=True,
                                     trim_whitespace=False,
                                    error_messages={
                                        "blank": "Пароль должен состоять из символов",
                                        "required": "Заполните пароль для регистрации",
                                        "min_length": "Слишком короткий пароль (минимум {min_length} символов)",
                                        "max_length": "Слишком длинный пароль(максимум {max_length} символов)"}
                                     )


class SignInSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3, max_length=150)
    password = serializers.CharField(min_length=6,
                                     max_length=128,
                                     write_only=True,
                                     trim_whitespace=False)



