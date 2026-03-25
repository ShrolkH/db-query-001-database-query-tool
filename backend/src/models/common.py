"""Base Pydantic model with camelCase JSON serialization."""

from pydantic import BaseModel, ConfigDict


def to_camel_case(field_name: str) -> str:
    """Convert snake_case to camelCase."""
    parts = field_name.split("_")
    return parts[0] + "".join(word.capitalize() for word in parts[1:])


class CamelModel(BaseModel):
    """Base model that serializes to camelCase JSON."""

    model_config = ConfigDict(
        alias_generator=to_camel_case,
        populate_by_name=True,
        from_attributes=True,
    )
