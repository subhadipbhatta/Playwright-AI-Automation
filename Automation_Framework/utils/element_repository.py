"""
Compatibility wrapper for the canonical ElementRepository implementation.
This module existed as a lightweight skeleton; to avoid duplication we forward
to the SQL-backed repository under `self_healing.element_repository`.
"""
from Automation_Framework.self_healing.element_repository import ElementRepository as _CanonicalElementRepository


class ElementRepository(_CanonicalElementRepository):
    """Thin subclass preserving the original name and location for imports.
    Use `Automation_Framework.self_healing.element_repository.ElementRepository`
    for full feature access.
    """
    pass
