"""Models shared by the applications.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.core.models.time_stamped_model import TimeStampedModel
from apps.core.models.history_entry import HistoryEntry

__all__ = [
    "TimeStampedModel",
    "HistoryEntry",
]
