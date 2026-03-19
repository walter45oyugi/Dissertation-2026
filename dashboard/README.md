## Dashboard Folder

This folder will contain the Django-based dashboard for the dissertation project:

- Django project and app files (e.g. `manage.py`, project settings).
- Views, URLs, templates, and static assets for:
  - Overview page (key figures and findings).
  - Forecast page (interactive load forecasts).
  - System-health KPIs (current, voltage, imbalance, power factor).

The analytical models and figures are kept in the parent `Thesis` folder; the dashboard will load:

- Saved models from `../models/` (to be created).
- Figures from `../figures/` (to be created).

