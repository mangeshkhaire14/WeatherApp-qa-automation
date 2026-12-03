"""Validate capstone artifacts against the supported JSON Schema subset."""

from __future__ import annotations

import re
from typing import Any


SUPPORTED_KEYWORDS = {
    "$schema",
    "$id",
    "title",
    "description",
    "type",
    "properties",
    "required",
    "additionalProperties",
    "items",
    "enum",
    "minItems",
    "maxItems",
    "minLength",
    "maxLength",
    "pattern",
    "minimum",
    "maximum",
}


def validate_instance(instance: Any, schema: dict[str, Any]) -> list[str]:
    """Return validation errors for an instance and a supported schema."""
    errors: list[str] = []
    _validate(instance, schema, "$", errors)
    return errors


def _validate(instance: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    unsupported = set(schema) - SUPPORTED_KEYWORDS
    if unsupported:
        errors.append(f"{path}: unsupported schema keyword(s): {', '.join(sorted(unsupported))}")
        return

    expected_type = schema.get("type")
    if expected_type and not _matches_type(instance, expected_type):
        errors.append(f"{path}: expected {expected_type}")
        return

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value is not one of {schema['enum']!r}")

    if isinstance(instance, dict):
        for required_key in schema.get("required", []):
            if required_key not in instance:
                errors.append(f"{path}: missing required property {required_key!r}")

        properties = schema.get("properties", {})
        for key, value in instance.items():
            child_schema = properties.get(key)
            if child_schema is not None:
                _validate(value, child_schema, f"{path}.{key}", errors)
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected property {key!r}")
            elif isinstance(schema.get("additionalProperties"), dict):
                _validate(value, schema["additionalProperties"], f"{path}.{key}", errors)

    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            errors.append(f"{path}: must contain at least {schema['minItems']} item(s)")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: must contain at most {schema['maxItems']} item(s)")
        if isinstance(schema.get("items"), dict):
            for index, value in enumerate(instance):
                _validate(value, schema["items"], f"{path}[{index}]", errors)

    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            errors.append(f"{path}: must be at least {schema['minLength']} character(s)")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: must be at most {schema['maxLength']} character(s)")
        pattern = schema.get("pattern")
        if pattern and re.search(pattern, instance) is None:
            errors.append(f"{path}: does not match pattern {pattern!r}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: must be greater than or equal to {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: must be less than or equal to {schema['maximum']}")


def _matches_type(instance: Any, expected_type: str) -> bool:
    type_map = {
        "array": lambda value: isinstance(value, list),
        "boolean": lambda value: isinstance(value, bool),
        "integer": lambda value: isinstance(value, int) and not isinstance(value, bool),
        "null": lambda value: value is None,
        "number": lambda value: isinstance(value, (int, float)) and not isinstance(value, bool),
        "object": lambda value: isinstance(value, dict),
        "string": lambda value: isinstance(value, str),
    }
    matcher = type_map.get(expected_type)
    if matcher is None:
        raise ValueError(f"Unsupported JSON Schema type: {expected_type}")
    return matcher(instance)
