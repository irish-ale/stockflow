from dataclasses import dataclass, field


@dataclass(frozen=True)
class User:
    id: int
    login: str
    password_hash: str = field(repr=False)
    full_name: str
    role_code: str
    role_name: str
    is_active: bool
