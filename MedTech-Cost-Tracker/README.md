# MedTech Cost Tracker

A lightweight Flask application for recording and reviewing expenditure associated with medical technology services. Track medical equipment purchases, clinical consumables, maintenance, calibration, software and training costs in one place.

> **Scope and safety:** This is an educational/admin cost-tracking project, not a medical device, clinical decision-support system or regulated finance system. Do not enter patient-identifiable, clinical, commercially sensitive or otherwise confidential information. It has not been validated for operational use in a healthcare organisation.

## Features

- Dashboard with total recorded spend, record count and category breakdown
- Create, view, search, edit and delete cost records
- Record description, amount in GBP, date, supplier/provider and category
- Add custom cost categories while preventing duplicate names
- Category-level spend summary and record counts
- SQLite database created automatically on first run
- Responsive interface for desktop and mobile screens

## Technology

- **Backend:** Python, Flask
- **Database:** SQLite with Flask-SQLAlchemy
- **Frontend:** HTML templates and CSS

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/medtech-cost-tracker.git
cd medtech-cost-tracker
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The SQLite database and default categories are created automatically on startup.

## Using the app

1. Select **Add cost record** to log an equipment purchase, consumable order, service visit, calibration or other cost.
2. Enter a description, amount, date, category and (optionally) supplier.
3. Use **Cost records** to search, edit or delete entries.
4. Use **Reports** to view totals grouped by category.
5. Use **Categories** to add categories that match your service.

## Project structure

```text
medtech-cost-tracker/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── records.html
    ├── record_form.html
    ├── categories.html
    └── summary.html
```

## Configuration and deployment notes

- The app uses SQLite for local development. The database file is generated locally and excluded from Git.
- Before deploying anywhere beyond your own machine, set a strong secret key through an environment variable, disable Flask debug mode, use a production WSGI server, and review authentication, authorisation, backups, audit logging, input validation and data-protection requirements.
- The current app is intended for local demonstration. It does not include user accounts or access controls.

## Ideas for future development

- Equipment register with asset IDs, locations and warranty dates
- Planned maintenance and calibration due-date reminders
- CSV export and date-range reporting
- Role-based access and audit history
- Multi-currency support and budget thresholds

## License

No licence has been specified. Add a `LICENSE` file before allowing others to reuse or redistribute this project.
