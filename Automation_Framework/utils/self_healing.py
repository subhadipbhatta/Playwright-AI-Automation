"""
Compatibility wrapper for the canonical SelfHealingEngine implementation.
This module previously contained a small skeleton; forward to the richer
implementation at `self_healing.healing_engine` to avoid duplication.
"""
from Automation_Framework.self_healing.healing_engine import SelfHealingEngine as _CanonicalSelfHealingEngine


class SelfHealingEngine(_CanonicalSelfHealingEngine):
    """Thin subclass preserving historical import paths for backwards compatibility."""
    pass
