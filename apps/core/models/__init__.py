"""Models shared by the applications.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.core.models.time_stamped_model import TimeStampedModel
from apps.core.models.history_entry import HistoryEntry

__all__ = [
    "TimeStampedModel",
    "HistoryEntry",
]
