# 📧 Email Automation & Reminder System

> **Enterprise-Grade Python Automation Project** — Built for Python Developers, HR Teams, Operations, Sales, and Business Productivity roles.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)
![Dash](https://img.shields.io/badge/Dashboard-Dash%20by%20Plotly-00BCD4?style=flat&logo=plotly)
![Pandas](https://img.shields.io/badge/Data-Pandas-150458?style=flat&logo=pandas)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)
![Mode](https://img.shields.io/badge/Mode-Dry--Run%20Safe-brightgreen?style=flat)

---

## 📌 Project Overview

The **Email Automation & Reminder System** is a complete, production-inspired Python project that automates the process of sending scheduled email reminders to a contact list. It features an **enterprise-level dark/light-theme dashboard** built with Dash by Plotly, CSV-based contact and reminder management, template-driven personalized emails, a dry-run simulation mode, and a full reporting engine.

This project demonstrates real-world automation skills valued by companies in HR, Sales, Operations, and Engineering.

---

## 🚨 Problem Statement

Companies waste hours manually sending reminder emails — meeting alerts, HR notices, payment reminders, follow-ups, and task notifications. Manual processes lead to missed reminders, inconsistent communication, and high operational overhead.

This system **automates the entire workflow**: load contacts → personalize messages → schedule reminders → dispatch emails → track status → generate reports.

---

## 🏭 Industry Relevance

| Department     | Use Case                                                  |
|---------------|-----------------------------------------------------------|
| HR             | Onboarding reminders, review alerts, policy notifications |
| Sales          | Follow-up emails, renewal alerts, proposal reminders      |
| Operations     | Task deadlines, status update notifications               |
| Finance        | Invoice reminders, payment due alerts                     |
| L&D            | Webinar reminders, training session alerts                |
| Engineering    | Sprint meeting alerts, deployment notifications           |

---

## ✨ Features

- 🖥️ **Enterprise Dashboard** — Dash by Plotly with dark/light theme toggle
- 👥 **Contact Management** — Add, search, delete contacts via dashboard
- 🔔 **Reminder Scheduling** — Schedule reminders with type, priority, date, time
- 📧 **Email Composer** — Live email preview with personalized template rendering
- 📝 **Template Editor** — Edit all 6 email templates directly from the dashboard
- 🚀 **Scheduler Engine** — One-click bulk dispatch of all pending reminders
- 🧪 **Dry-Run Mode** — Full simulation without sending real emails
- 📊 **Reports & Analytics** — Dispatch log, status charts, CSV export
- 📁 **Logging** — Full structured log file of all operations
- 🔒 **Secure** — Password stored in `.env`, never in code

---

## 🛠️ Tech Stack

| Layer          | Technology                          |
|---------------|--------------------------------------|
| Language       | Python 3.9+                         |
| Dashboard      | Dash by Plotly + Bootstrap           |
| Charts         | Plotly Graph Objects                 |
| Data           | Pandas, CSV                          |
| Email          | smtplib, email.message (stdlib)      |
| Scheduling     | threading, datetime                  |
| Config         | python-dotenv (.env)                 |
| Logging        | Python logging module                |
| Packaging      | requirements.txt, venv               |

---

## 📁 Folder Structure

```
Email-Automation-Reminder-System/
│
├── data/
│   ├── contacts.csv          # Contact list (name, email, dept, role)
│   └── reminders.csv         # Reminder schedule (type, date, time, status)
│
├── templates/
│   ├── meeting_alert.txt     # Meeting alert email template
│   ├── hr_reminder.txt       # HR reminder email template
│   ├── follow_up.txt         # Follow-up email template
│   ├── payment_reminder.txt  # Payment reminder email template
│   ├── task_notification.txt # Task notification email template
│   └── webinar_reminder.txt  # Webinar reminder email template
│
├── src/
│   ├── __init__.py
│   ├── config.py             # Central configuration
│   ├── contact_manager.py    # Contact CRUD operations
│   ├── reminder_manager.py   # Reminder CRUD operations
│   ├── template_engine.py    # Template loading & personalization
│   ├── email_sender.py       # SMTP / Dry-Run email dispatch
│   ├── scheduler.py          # Background scheduler engine
│   ├── report_generator.py   # CSV report generation
│   └── logger_setup.py       # Logging configuration
│
├── outputs/
│   └── email_report.csv      # Generated dispatch report
│
├── logs/
│   └── automation.log        # Full operation log
│
├── images/                   # Screenshots for GitHub/README
├── docs/                     # Documentation files
│
├── dashboard.py              # Main Dash enterprise dashboard
├── main.py                   # CLI entry point
├── setup.bat                 # One-click Windows setup
├── run_dashboard.bat         # Launch dashboard (Windows)
├── run_cli.bat               # Run CLI dry-run (Windows)
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

---

## ⚙️ Setup Instructions (Windows)

### Option A: One-Click Setup (Recommended)

```
1. Extract the project ZIP file
2. Double-click setup.bat
3. Wait for installation to complete
4. Double-click run_dashboard.bat
5. Open browser → http://127.0.0.1:8050
```

### Option B: Manual Setup

```bash
# Step 1: Clone / extract project
cd Email-Automation-Reminder-System

# Step 2: Create virtual environment
python -m venv venv

# Step 3: Activate (Windows)
venv\Scripts\activate

# Step 4: Install dependencies
pip install -r requirements.txt

# Step 5: Create .env file
copy .env.example .env
```

---

## 🔐 Environment Variable Setup

Edit the `.env` file:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
SENDER_NAME=AutoMail System
DRY_RUN=True
```

> ⚠️ **Never commit your real `.env` file to GitHub.** It is already in `.gitignore`.

---

## ▶️ How to Run

### Launch the Enterprise Dashboard
```bash
python dashboard.py
# OR double-click run_dashboard.bat
```
Open browser → **http://127.0.0.1:8050**

### Run CLI Dry-Run Mode
```bash
python main.py
# OR double-click run_cli.bat
```

---

## 🖥️ Dashboard Pages

| Page              | What It Does                                               |
|------------------|------------------------------------------------------------|
| Overview          | Metrics, charts, status distribution, recent reminders     |
| Contact Management| Add/search/delete contacts, live table view               |
| Reminders         | Schedule reminders with full form, view all reminders      |
| Email Composer    | Live email preview + one-click dry-run send               |
| Template Editor   | Edit all 6 email templates with placeholder reference      |
| Scheduler         | Bulk dispatch engine, reset, run results                  |
| Reports           | Full dispatch log, CSV export, clear report               |

---

## 📸 Sample Output

### Terminal (CLI Mode)
```
╔══════════════════════════════════════════════════════════════╗
║         EMAIL AUTOMATION & REMINDER SYSTEM                   ║
║         Mode: DRY-RUN (Safe Simulation)                      ║
╚══════════════════════════════════════════════════════════════╝

📊 REMINDER SUMMARY
──────────────────────────────────────────
  Total Reminders : 10
  Pending         : 10
  Sent            : 0
  Failed          : 0

🚀 Running all pending reminders in DRY-RUN mode...

═══════════════════════════════════════════════════════════════
  📧  DRY-RUN EMAIL PREVIEW
═══════════════════════════════════════════════════════════════
  To      : Arjun Sharma <arjun.sharma@example.com>
  Subject : Sprint Planning Meeting Tomorrow
  Time    : 2025-05-15 09:00:00
─────────────────────────────────────────────────────────────
...
```
---

# 🖼️ Project Preview

## 📊 Dashboard Preview

<p align="center">
  <img src="./images/dashboard.png" alt="Dashboard Preview" width="100%">
</p>

---

## 🎥 System Demo GIF

<p align="center">
  <img src="./images/email-automation-reminder-gif.gif" alt="System Demo GIF" width="100%">
</p>

---

## 🎓 Learning Outcomes

After completing this project, you will understand:

- Python modular project structure
- CSV data management with Pandas
- Email automation using smtplib (SMTP)
- Template-driven personalized communication
- Enterprise dashboard development with Dash
- Plotly charts and data visualization
- Environment variable security with python-dotenv
- Python logging and structured report generation
- Threading for background scheduling
- GitHub project documentation and workflow

---

## 🤝 Contributing

This is a student proof-of-work project. Feel free to fork and extend it with:
- Database integration (SQLite/PostgreSQL)
- Real SMTP email sending
- Scheduled cron jobs
- REST API layer with FastAPI
- Docker containerization

---

## 📄 License

MIT License — Free to use for educational and professional purposes.

---

## 👨‍💻 Author

Built as a Python course project demonstrating enterprise-level automation skills.

> ⭐ Star this repo if you found it helpful!
