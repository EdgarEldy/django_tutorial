"""Build a cache key that holds no personal data and no forbidden character.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import hashlib


def _key(*parts):
    """Build a cache key that holds no personal data and no forbidden character."""
    return "auth:" + hashlib.sha256("|".join(parts).lower().encode()).hexdigest()
