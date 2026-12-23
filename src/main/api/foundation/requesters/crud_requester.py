
from typing import Optional

import requests
from requests import Response
import allure

from src.main.api.configs.configs import Config
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.models.base_model import BaseModel


class CrudRequester(HttpRequester):

    def post(self, model: Optional[BaseModel]) -> BaseModel | Response:
        body = model.model_dump(by_alias=True) if model is not None else None
        url = f"{Config.fetch('backendUrl').rstrip('/')}{self.endpoint.value.url}"

        with allure.step(f"POST {url}"):
            allure.attach(
                str(body),
                "Request body",
                attachment_type=allure.attachment_type.JSON
            )

        response = requests.post(
            url=url,
            headers=self.request_spec,
            json=body,
            timeout=10
        )

        allure.attach(
            response.text,
            "Response body",
            attachment_type=allure.attachment_type.JSON
        )

        self.response_spec(response)
        return response

    def delete(self, user_id: int) -> BaseModel | Response:
        url = (
            f"{Config.fetch('backendUrl').rstrip('/')}"
            f"{self.endpoint.value.url}/{user_id}"
        )

        print(f"DELETE URL: {url}")
        print(f"DELETE USER ID: {user_id}")

        response = requests.delete(
            url=url,
            headers=self.request_spec,
            timeout=10
        )

        print(f"DELETE STATUS: {response.status_code}")
        print(f"DELETE RESPONSE: {response.text}")

        self.response_spec(response)
        return response
