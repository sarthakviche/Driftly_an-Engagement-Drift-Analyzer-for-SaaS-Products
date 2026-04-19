"""
app/api/dependencies.py
───────────────────────
Shared FastAPI dependency functions.
"""

from fastapi import Header


def get_current_org(x_org_id: int = Header(default=1, alias="X-Org-ID")) -> int:
    """Read the X-Org-ID request header, defaulting to org 1."""
    return x_org_id
