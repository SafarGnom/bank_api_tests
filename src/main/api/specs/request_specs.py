
import requests
from src.main.api.configs.configs import Config
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.login_user_response import LoginUserResponse


class RequestSpecs:

    @staticmethod
    def base_url():
        return Config.fetch("backendUrl", "http://localhost:4111/api").rstrip("/")

    @staticmethod
    def base_headers():
        return {
            "Content-Type": "application/json",
            "accept": "application/json"
        }

    @staticmethod
    def auth_headers(username: str, password: str):
        request = LoginUserRequest(username=username, password=password)

        response = requests.post(
            url=f"{RequestSpecs.base_url()}/auth/token/login",
            json=request.model_dump(),
            headers=RequestSpecs.base_headers(),
            timeout=10
        )

        if response.status_code == 200:
            response_data = LoginUserResponse(**response.json())
            print(f"Авторизация: {username}")
            print(f"Роль: {response_data.user.role}")
            token = response_data.token

            headers = RequestSpecs.base_headers()
            headers["Authorization"] = f"Bearer {token}"
            return headers

        raise Exception(
            f"Failed to login: {response.status_code}, {response.text}"
        )

    @staticmethod
    def anauth_headers():
        return RequestSpecs.base_headers()
