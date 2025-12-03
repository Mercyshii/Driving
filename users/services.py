from typing import Optional

from django.contrib.auth import get_user_model


User = get_user_model()


def create_user_with_role(
    username: str,
    email: str,
    password: str,
    role: str,
    school=None,
    branch=None,
) -> User:
    user = User(username=username, email=email, role=role, school=school, branch=branch)
    user.set_password(password)
    user.save()
    return user
