from enum import Enum


class Action(str, Enum):
    DB_READ = "DB_READ"
    DB_CREATE = "DB_CREATE"
    DB_UPDATE = "DB_UPDATE"
    DB_DELETE = "DB_DELETE"

    EMAIL_READ = "EMAIL_READ"
    EMAIL_WRITE = "EMAIL_WRITE"
    EMAIL_SEND = "EMAIL_SEND"