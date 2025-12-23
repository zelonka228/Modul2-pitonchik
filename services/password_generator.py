import random
import string

class PasswordGenerator:
    @staticmethod
    def generate(length: int = 16) -> str:
        chars = string.ascii_letters + string.digits + "!@#$%^&*()"
        return "".join(random.choice(chars) for _ in range(length))
