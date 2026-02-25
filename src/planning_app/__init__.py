"""Core domain package for the planning + time-registration MVP."""

from .auth import AuthUser, AuthenticationError, authenticate, hash_password, verify_password
from .hours import HourEntry, CalculatedHourEntry, HourValidationError, calculate_hours
from .service import Actor, PlanningAppService, AuthorizationError, DomainError

__all__ = [
    "AuthUser",
    "AuthenticationError",
    "authenticate",
    "hash_password",
    "verify_password",
    "HourEntry",
    "CalculatedHourEntry",
    "HourValidationError",
    "calculate_hours",
    "Actor",
    "PlanningAppService",
    "AuthorizationError",
    "DomainError",
]
