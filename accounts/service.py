from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from accounts.exceptions import UserAlreadyExistsError

User = get_user_model()


class RegistrationService:
    def create_new_user(self, username, password):
        normalized_username = User.normalize_username(username)
        try:
            with transaction.atomic():
                return User.objects.create_user(
                    username=normalized_username, password=password
                )
        except IntegrityError:
            if normalized_username and self.check_user_in_db_by_username(
                username=normalized_username
            ):
                raise UserAlreadyExistsError(
                    {"message": "пользователь с таким именем уже существует"}
                )
            raise

    @staticmethod
    def check_user_in_db_by_username(username):
        if User.objects.filter(username=username).exists():
            return User.objects.get(username=username)
        return False
