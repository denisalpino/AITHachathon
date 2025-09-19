from typing import get_origin, get_args, Union, List, Dict, Any
from pydantic import BaseModel
from enum import Enum
import types

def type_signature(
    tp: Any,
    indent_level=0,
    indent_str="  ",
    include_descriptions=False
) -> str:
    """
    Recursively generates a type signature string for a given type.

    This function handles various type constructs including built-in types,
    Pydantic models, Enums, Lists, Dicts, Unions, Optionals, and other generics.
    It supports recursive processing of nested types with proper indentation.

    Args:
        tp: The type to generate a signature for. Can be a built-in type,
            Pydantic model, Enum, or generic type.
        indent_level: Current indentation level for formatting nested structures.
            Defaults to 0.
        indent_str: String used for each indentation level. Defaults to two spaces.
        include_descriptions: Whether to include field descriptions from Pydantic
            Field annotations. Defaults to False.

    Returns:
        A string representation of the type signature with proper formatting.

    Raises:
        RecursionError: If the type structure is too deeply nested (exceeds
            maximum recursion depth).
        TypeError: If an unsupported type construct is encountered that cannot
            be processed.

    Examples:
        >>> type_signature(str)
        'str'
        >>> type_signature(List[int])
        'List[int]'
        >>> type_signature(Optional[str])
        'Optional[str]'
    """
    origin = get_origin(tp)

    # Handle regular types
    if origin is None:
        # Handle Enum types - convert to Literal with all values
        if isinstance(tp, type) and issubclass(tp, Enum):
            values = [repr(m.value) for m in tp]
            return f"Literal[{', '.join(values)}]"

        # Handle BaseModel types
        if isinstance(tp, type) and issubclass(tp, BaseModel):
            return model_signature(tp, indent_level, indent_str, include_descriptions)

        # Handle built-in types
        if tp is list:
            return "List[Any]"
        if tp is dict:
            return "Dict[Any, Any]"

        # Handle other types - use their name without module prefix
        type_name = getattr(tp, "__name__", str(tp))
        if hasattr(tp, "__module__") and tp.__module__ != "builtins":
            # Remove module prefix for custom types
            type_name = type_name.split(".")[-1]
        return type_name

    # Handle List types
    if origin in (list, List):
        inner = type_signature(
            get_args(tp)[0], indent_level + 1, indent_str, include_descriptions
        )
        return f"List[{inner}]"

    # Handle Dict types
    if origin in (dict, Dict):
        k, v = get_args(tp) or (Any, Any)
        key_str = type_signature(k, indent_level + 1, indent_str, include_descriptions)
        val_str = type_signature(v, indent_level + 1, indent_str, include_descriptions)
        return f"Dict[{key_str}, {val_str}]"

    # Handle Union types including Optional
    if origin is Union or (hasattr(types, 'UnionType') and origin is types.UnionType):
        args = get_args(tp)
        if type(None) in args:
            non_none = [a for a in args if a is not type(None)][0]
            inner = type_signature(non_none, indent_level + 1, indent_str, include_descriptions)
            return f"Optional[{inner}]"
        types_str = (
            type_signature(a, indent_level + 1, indent_str, include_descriptions)
            for a in args
        )
        return " | ".join(types_str)

    return str(tp).split(".")[-1]  # Remove module prefix

def model_signature(
    model: type[BaseModel],
    indent_level=0, indent_str="  ",
    include_descriptions=False
) -> str:
    """
    Generates a formatted signature string for a Pydantic model.

    This function processes a Pydantic model and generates a JSON-like representation
    of its structure, including field names and types. It supports recursive processing
    of nested models, optional inclusion of field descriptions, and proper formatting
    with configurable indentation.

    Args:
        model: A Pydantic BaseModel class to generate the signature for.
        indent_level: Current indentation level for formatting nested structures.
            Defaults to 0.
        indent_str: String used for each indentation level. Defaults to two spaces.
        include_descriptions: Whether to include field descriptions from Pydantic
            Field annotations. Defaults to False.

    Returns:
        A string representation of the model signature with proper JSON-like formatting.

    Raises:
        ValueError: If the provided model is not a valid Pydantic BaseModel subclass.
        RecursionError: If the model structure is too deeply nested (exceeds
            maximum recursion depth).

    Examples:
        >>> class SimpleModel(BaseModel):
        ...     name: str = Field(..., description="A name field")
        ...     value: int
        >>> print(model_signature(SimpleModel))
        {
          "name": str,
          "value": int
        }
        >>> print(model_signature(SimpleModel, include_descriptions=True))
        {
          "name": str,  # A name field
          "value": int
        }
    """
    # Validate input
    if not (isinstance(model, type) and issubclass(model, BaseModel)):
        raise ValueError("Model must be a Pydantic BaseModel class")

    current_indent = indent_str * indent_level
    inner_indent = indent_str * (indent_level + 1)

    fields = []
    for name, f in model.model_fields.items():
        # Skip excluded fields
        if getattr(f, "exclude", False):
            continue

        field_type = type_signature(
            f.annotation, indent_level + 1, indent_str, include_descriptions
        )
        field_str = f'{inner_indent}"{name}": {field_type}'

        # Add description if requested and available
        if include_descriptions and hasattr(f, "description") and f.description:
            # Escape any quotes in the description
            desc = f.description.replace('"', '\\"')
            field_str += f',  # {desc}'

        fields.append(field_str)

    if not fields:
        return "{}"

    fields_str = ",\n".join(fields)
    return f"{{\n{fields_str}\n{current_indent}}}"