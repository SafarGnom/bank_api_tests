import pytest

@pytest.mark.ui
class TestFailed:


    def test_open_vk(self, page):
        page.goto("https://lavka.yandex.ru/")
        assert "Example Domain" in page.title()