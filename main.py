# =============================================================================
# main.py - CLI Entry Point
# Email Automation & Reminder System
# =============================================================================

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.logger_setup    import setup_logging
from src.reminder_manager import get_reminders_summary
from src.scheduler        import run_all_pending
from src.report_generator import get_report_summary


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║         EMAIL AUTOMATION & REMINDER SYSTEM                   ║
║         Enterprise-Grade Python Automation Project           ║
║         Mode: DRY-RUN (Safe Simulation)                      ║
╚══════════════════════════════════════════════════════════════╝
    """)


def print_summary():
    rs = get_reminders_summary()
    print("\n📊 REMINDER SUMMARY")
    print("─" * 40)
    print(f"  Total Reminders : {rs['total']}")
    print(f"  Pending         : {rs['pending']}")
    print(f"  Sent            : {rs['sent']}")
    print(f"  Failed          : {rs['failed']}")
    print(f"  Cancelled       : {rs['cancelled']}")


def run_cli():
    print_banner()
    setup_logging()
    print_summary()

    print("\n🚀 Running all pending reminders in DRY-RUN mode...\n")
    results = run_all_pending(dry_run=True)

    if not results:
        print("\n✅ No pending reminders to process.\n")
        return

    print(f"\n📬 DISPATCH RESULTS ({len(results)} processed)")
    print("─" * 65)
    for r in results:
        status_icon = {"Dry-Run": "🧪", "Sent": "✅", "Failed": "❌"}.get(r["status"], "⏳")
        print(f"  {status_icon}  [{r['reminder_id']}] {r['name']} <{r['email']}>")
        print(f"       Subject : {r['subject']}")
        print(f"       Status  : {r['status']} | {r['timestamp']}")
        print()

    rp = get_report_summary()
    print("─" * 65)
    print(f"📁 Report saved to: outputs/email_report.csv")
    print(f"📋 Log saved to   : logs/automation.log")
    print(f"\n✅ Done! Processed {len(results)} reminders (Dry-Run mode).\n")


def run_dashboard():
    """Launch the Dash enterprise dashboard."""
    print_banner()
    setup_logging()
    print("\n🖥️  Launching Enterprise Dashboard...")
    print("   Open your browser at: http://127.0.0.1:8050\n")
    os.system("python dashboard.py")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--dashboard" in args or "-d" in args:
        run_dashboard()
    else:
        run_cli()
