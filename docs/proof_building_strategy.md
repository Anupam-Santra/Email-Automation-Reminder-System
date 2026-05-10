# 📅 Day-Wise Proof Building Strategy
## Email Automation & Reminder System

---

## Day 1 — Project Setup & Structure

**What to do:**
- Extract the ZIP and open in VS Code
- Run `setup.bat` to install dependencies
- Verify folder structure in VS Code Explorer
- Run `python main.py` to confirm basic output

**Screenshot to capture:**
- VS Code with project folder open (Explorer panel visible)
- Terminal showing `setup.bat` running successfully
- Terminal showing `pip install -r requirements.txt` complete

**Git commit:**
```
git init
git add .
git commit -m "feat: initial project setup with folder structure and dependencies"
```

---

## Day 2 — Contact CSV & Email Templates

**What to do:**
- Open `data/contacts.csv` and review all 10 sample contacts
- Open `data/reminders.csv` and review all 10 reminders
- Open each `.txt` template in the `templates/` folder
- Launch dashboard: `run_dashboard.bat` → visit Contacts page
- Take screenshots of the Contacts table and Reminders table

**Screenshot to capture:**
- `data/contacts.csv` open in VS Code
- Dashboard → Contacts page showing all contacts
- Dashboard → Reminders page showing all reminders

**Git commit:**
```
git add data/ templates/
git commit -m "feat: add sample contacts, reminders CSV and 6 email templates"
```

---

## Day 3 — Email Personalization & Composer

**What to do:**
- Launch dashboard
- Go to Email Composer page
- Select a contact → Select reminder type → Click "Preview Email"
- Take a screenshot of the personalized email preview
- Click "Send / Simulate Now" → Observe dry-run confirmation

**Screenshot to capture:**
- Email Composer page with preview filled in
- Alert message after clicking Send

**Git commit:**
```
git add src/template_engine.py src/email_sender.py dashboard.py
git commit -m "feat: email personalization engine and composer with live preview"
```

---

## Day 4 — Scheduler & Dry-Run Dispatch

**What to do:**
- Launch dashboard → Go to Scheduler page
- Click "Run All Pending (Dry-Run)"
- Watch the results table populate with all 10 reminders
- Open `logs/automation.log` in VS Code to see log output
- Run CLI mode: `python main.py` in terminal

**Screenshot to capture:**
- Scheduler page after clicking Run (showing results table)
- Terminal output showing DRY-RUN email previews
- `logs/automation.log` open showing entries

**Git commit:**
```
git add src/scheduler.py src/logger_setup.py
git commit -m "feat: background scheduler engine with dry-run dispatch and logging"
```

---

## Day 5 — Reports & Analytics

**What to do:**
- After running the scheduler, go to Reports page
- Take screenshot of the dispatch log table
- Click "Export CSV" → download `email_report.csv`
- Open `outputs/email_report.csv` in VS Code
- Review the Overview page charts (donut, bar chart)

**Screenshot to capture:**
- Reports page with full dispatch log
- `outputs/email_report.csv` open in VS Code
- Overview page with charts loaded

**Git commit:**
```
git add src/report_generator.py outputs/email_report.csv logs/automation.log
git commit -m "feat: CSV report generation and analytics dashboard with Plotly charts"
```

---

## Day 6 — GitHub Documentation & Final Push

**What to do:**
- Create GitHub repository: `Email-Automation-Reminder-System`
- Add description: "Enterprise Email Reminder Automation System built with Python, Dash by Plotly, and pandas — featuring dry-run simulation, template engine, scheduler, and analytics dashboard."
- Add topics: `python`, `automation`, `email`, `dash`, `plotly`, `pandas`, `reminder-system`, `enterprise`, `smtplib`
- Move all screenshots to `images/` folder
- Verify `.gitignore` excludes `.env`
- Push all code

**Git commands:**
```bash
git remote add origin https://github.com/YOUR_USERNAME/Email-Automation-Reminder-System.git
git branch -M main
git push -u origin main
```

**Final commit:**
```
git add images/ README.md docs/
git commit -m "docs: add screenshots, README, interview prep, and proof-of-work documentation"
git push
```

---

## ✅ What to Never Upload

| Item              | Reason                                      |
|------------------|---------------------------------------------|
| `.env`            | Contains real email and password            |
| `venv/`           | Large folder, auto-generated                |
| `__pycache__/`    | Auto-generated Python bytecode              |
| Any real passwords| Security risk                               |

## ✅ What's Safe to Upload

| Item                    | Why Upload                                 |
|------------------------|--------------------------------------------|
| `.env.example`          | Shows structure without real credentials   |
| `outputs/email_report.csv` | Shows project working output           |
| `logs/automation.log`   | Demonstrates logging works                |
| `images/` screenshots   | Proof-of-work evidence                    |
| All `.py` files         | Core project code                         |
| All `.csv` data files   | Sample data (no sensitive info)            |
| All `.txt` templates    | Email templates                           |
