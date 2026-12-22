import os
from collections.abc import Mapping

PREFIX = "AIRFLOW_"
LEGACY_PREFIXES = ("FREEFALL_", "CHE_")
PREFIXES = (PREFIX, *LEGACY_PREFIXES)


def variable(name: str, environ: Mapping[str, str] | None = None) -> str | None:
    """The value of `AIRFLOW_<name>`, else of the older `FREEFALL_<name>` and `CHE_<name>`, else None.

    The newest name wins whenever it is set, even to an empty value, as in the Mac client.

    Args:
        name: The variable's name without its prefix, such as `"BRAIN"`.
        environ: The variables to read; the process environment when None.
    """
    variables = os.environ if environ is None else environ

    return next((variables[prefix + name] for prefix in PREFIXES if prefix + name in variables), None)
