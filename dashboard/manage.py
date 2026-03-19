#!/usr/bin/env python
"""
Minimal manage.py for the Django dashboard project.

Run commands from this folder, e.g.:
    python manage.py runserver
"""

import os
import sys


def main() -> None:
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dashboard_project.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

