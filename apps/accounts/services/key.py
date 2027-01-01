"""Build a cache key that holds no personal data and no forbidden character.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import hashlib


def _key(*parts):
    """Build a cache key that holds no personal data and no forbidden character."""
    return "auth:" + hashlib.sha256("|".join(parts).lower().encode()).hexdigest()
