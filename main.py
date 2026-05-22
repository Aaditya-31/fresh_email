import os
import sys
import time
from typing import Dict, List

# Reconfigure terminal encoding to UTF-8 on Windows to safely output emoji graphics
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stdin.reconfigure(encoding='utf-8')
    except Exception:
        pass

from agents import EmailOrchestrator
from config import settings

# ANSI Color Codes for beautiful terminal styling
PURPLE = "\033[1;35m"
CYAN = "\033[1;36m"
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
RED = "\033[1;31m"
BOLD = "\033[1m"
RESET = "\033[0m"

# Sample Mock Emails representing the three priority classes
MOCK_EMAILS: List[Dict[str, str]] = [
    {
        "sender": "security-alerts@cloud.com",
        "subject": "CRITICAL URGENT: Production Database Outage - Immediate Action Required",
        "body": "The main production cluster (DB-01) is experiencing an active downtime. Customers are getting 500 errors. Please login to the dashboard and trigger failover restart ASAP. Payment gateway is also failing!"
    },
    {
        "sender": "product-manager@company.com",
        "subject": "Weekly product sync schedule & status updates",
        "body": "Hi team, our next weekly alignment is scheduled for Friday at 10 AM EST. Please make sure to update your project board tickets and prepare your monthly task report before the meeting."
    },
    {
        "sender": "deals@travelstore.com",
        "subject": "Special 50% discount coupon code inside! Save big on flights!",
        "body": "Don't miss out on our summer sale! Get up to 50% discount on flight tickets. Simply apply coupon code SUMMER50 at checkout. Subscribe to our daily digest newsletter for more weekly promotions."
    }
]

def print_header():
    print(f"\n{PURPLE}===================================================================={RESET}")
    print(f"{PURPLE}           ⚡ AETHER PRIORITY EMAIL REMINDER AGENT ⚡                {RESET}")
    print(f"{PURPLE}               (Design Pattern: Router-Worker)                      {RESET}")
    print(f"{PURPLE}===================================================================={RESET}")
    if settings.is_groq_configured:
        print(f"📡 {GREEN}Active Backend:{RESET} Groq LLM API ({settings.GROQ_MODEL})")
    else:
        print(f"📡 {YELLOW}Active Backend:{RESET} Heuristics Local Keyword Engine (Offline Mode)")
    print(f"====================================================================\n")

def run_sample_demonstration(orchestrator: EmailOrchestrator):
    print(f"{BOLD}Step 1: Running Built-in Pipeline Demonstration...{RESET}")
    print(f"We will feed 3 sample emails of varying urgency into our Router-Worker agent.\n")
    
    for i, mock_email in enumerate(MOCK_EMAILS, start=1):
        print(f"{CYAN}--- Incoming Email #{i} ---{RESET}")
        print(f"  {BOLD}From:{RESET} {mock_email['sender']}")
        print(f"  {BOLD}Subject:{RESET} {mock_email['subject']}")
        print(f"  {BOLD}Body:{RESET} {mock_email['body'][:80]}...\n")
        
        print(f"🤖 {BOLD}Router Agent is analyzing priority...{RESET}")
        time.sleep(0.5) # Add a tiny pause for standard agent-like feel
        
        result = orchestrator.process_email(mock_email)
        
        # Determine color of priority status
        prio = result["router_decision"]
        if prio == "High":
            prio_str = f"{RED}[HIGH]{RESET}"
        elif prio == "Medium":
            prio_str = f"{CYAN}[MEDIUM]{RESET}"
        else:
            prio_str = f"{GREEN}[LOW]{RESET}"
            
        print(f"📝 {BOLD}Router Decision:{RESET} Priority = {prio_str}")
        print(f"🧠 {BOLD}Router Reasoning:{RESET} {result['router_reasoning']}")
        print(f"⚙️  {BOLD}Worker Delegated:{RESET} {result['worker_name']}")
        print(f"📋 {BOLD}Worker Action Output:{RESET}")
        print(f"{result['action_taken']}")
        print("-" * 68 + "\n")

def run_interactive_loop(orchestrator: EmailOrchestrator):
    print(f"{BOLD}Step 2: Enter Interactive Input Loop{RESET}")
    print("You can now test the agent with your own custom emails. Type 'exit' at any prompt to quit.\n")
    
    while True:
        try:
            print(f"{PURPLE}------------------------------------------------------------{RESET}")
            sender = input(f"👤 {BOLD}Enter Sender Email:{RESET} ").strip()
            if sender.lower() == 'exit':
                break
            if not sender:
                sender = "anonymous@test.com"

            subject = input(f"✉️  {BOLD}Enter Email Subject:{RESET} ").strip()
            if subject.lower() == 'exit':
                break
            if not subject:
                print(f"{RED}Subject cannot be empty! Please try again.{RESET}")
                continue

            body = input(f"📝 {BOLD}Enter Email Body Content:{RESET} ").strip()
            if body.lower() == 'exit':
                break
            if not body:
                print(f"{RED}Body cannot be empty! Please try again.{RESET}")
                continue

            print(f"\n🤖 {BOLD}Router Agent is analyzing priority...{RESET}")
            
            custom_email = {
                "sender": sender,
                "subject": subject,
                "body": body
            }
            
            result = orchestrator.process_email(custom_email)
            
            prio = result["router_decision"]
            if prio == "High":
                prio_str = f"{RED}[HIGH]{RESET}"
            elif prio == "Medium":
                prio_str = f"{CYAN}[MEDIUM]{RESET}"
            else:
                prio_str = f"{GREEN}[LOW]{RESET}"
                
            print(f"\n📝 {BOLD}Router Decision:{RESET} Priority = {prio_str}")
            print(f"🧠 {BOLD}Router Reasoning:{RESET} {result['router_reasoning']}")
            print(f"⚙️  {BOLD}Worker Delegated:{RESET} {result['worker_name']}")
            print(f"📋 {BOLD}Worker Action Output:{RESET}")
            print(f"{result['action_taken']}")
            print()
            
        except (KeyboardInterrupt, EOFError):
            print("\nExiting interactive loop.")
            break

def main():
    # Make sure terminal ANSI formatting displays correctly on Windows cmd/powershell
    os.system("") 
    
    # Initialize the orchestrator (Router-Worker manager)
    orchestrator = EmailOrchestrator()
    
    # Clean previous daily digests to start fresh
    if os.path.exists("daily_digest.txt"):
        try:
            os.remove("daily_digest.txt")
        except Exception:
            pass
            
    print_header()
    
    # Part 1: Demonstrate with sample emails
    run_sample_demonstration(orchestrator)
    
    # Part 2: Interactive session
    run_interactive_loop(orchestrator)
    
    print(f"\n{GREEN}Thank you for running the Aether Email Agent demo! Goodbye.{RESET}\n")

if __name__ == "__main__":
    main()
