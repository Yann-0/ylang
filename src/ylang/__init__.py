"""Ylang — personal AI efficiency layer.

v0.8.0 adds operator skills, awesome-copilot skill ingest, and skill-aware
retrieval on the local-first control plane: MCP (stdio/HTTP), an
OpenAI-compatible gateway, an admin console (Portal), and CLI helpers.
Completions record explainable ``ModelResolution``; optional OTLP export
is off by default. Bounded native providers stay disabled. See ``docs/``.
"""

__version__ = "0.8.0"
__all__ = ["__version__"]
