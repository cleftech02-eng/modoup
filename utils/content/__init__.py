"""Authored Frontend Development curriculum.

Each phase module exposes ``MODULE`` with ten lessons, a twenty-question
examination and one practical project. Keeping the content in Python modules
means the seed can be re-read and reviewed like code, while the database stays
the single source of truth once seeded.
"""

from utils.content import phase1, phase2, phase3, phase4

PHASES = [phase1.MODULE, phase2.MODULE, phase3.MODULE, phase4.MODULE]

__all__ = ["PHASES"]
