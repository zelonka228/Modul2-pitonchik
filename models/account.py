from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Account:
    """Одна запись менеджера паролей.

    Хранение — в открытом виде (по требованию задания).
    """

    service: str = ""
    login: str = ""
    password: str = ""
    url: str = ""
    description: str = ""

    def to_dict(self) -> dict:
        return {
            "service": self.service,
            "login": self.login,
            "password": self.password,
            "url": self.url,
            "description": self.description,
        }

    @staticmethod
    def from_dict(d: dict) -> "Account":
        """Поддерживает старый формат (v3) и новый."""
        # Новый формат
        if "service" in d:
            return Account(
                service=str(d.get("service", "")),
                login=str(d.get("login", "")),
                password=str(d.get("password", "")),
                url=str(d.get("url", "")),
                description=str(d.get("description", "")),
            )

        # Старый формат: title/category
        return Account(
            service=str(d.get("title", "")),
            login=str(d.get("login", "")),
            password=str(d.get("password", "")),
            url=str(d.get("url", "")),
            description=str(d.get("category", "")),
        )
