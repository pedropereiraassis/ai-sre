"""ai-sre: a read-only agent for evidence-based incident investigation."""

from importlib.metadata import version

# Single source of truth for the version is pyproject.toml; read it from the
# installed distribution metadata instead of duplicating it here.
__version__ = version("ai-sre")
