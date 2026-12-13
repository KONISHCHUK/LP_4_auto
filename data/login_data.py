from dataclasses import dataclass

import pytest

LOCKED_OUT_ERROR = "Epic sadface: Sorry, this user has been locked out."


@dataclass(frozen=True)
class LoginCase:
    username: str
    error: str | None = None
    broken_images: bool = False
    timeout: int | None = None


class LoginDataProvider:
    """Наборы данных для параметризованного теста входа."""

    @staticmethod
    def cases():
        return [
            pytest.param(LoginCase("standard_user"), id="standard_user"),
            pytest.param(
                LoginCase("locked_out_user", error=LOCKED_OUT_ERROR), id="locked_out_user"
            ),
            pytest.param(LoginCase("problem_user", broken_images=True), id="problem_user"),
            pytest.param(
                LoginCase("performance_glitch_user", timeout=15), id="performance_glitch_user"
            ),
        ]
