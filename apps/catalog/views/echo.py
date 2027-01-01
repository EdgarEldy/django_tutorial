"""A file-like object that returns each line instead of storing it.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


class Echo:
    """A file-like object that returns each line instead of storing it.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def write(self, value):
        """Hand the line back to the caller."""
        return value
