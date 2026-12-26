"""Compile and review portable AI agent instructions."""
from .core import PromptSpec, SpecError, compile_prompt, audit_spec, load_spec

__all__ = ["PromptSpec", "SpecError", "compile_prompt", "audit_spec", "load_spec"]
__version__ = "0.1.0"
