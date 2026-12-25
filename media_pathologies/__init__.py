"""Generate small media files with known defects."""

__version__ = "1.0.0"

from .engine import MediaPathologiesError, generate, verify
from .recipes import RECIPES

__all__ = ["RECIPES", "MediaPathologiesError", "generate", "verify", "__version__"]
