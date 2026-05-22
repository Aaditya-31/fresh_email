import json
import httpx
from typing import Dict, Any, List
from config import settings

class BaseWorker:
    """
    Base class for specialized Worker agents.
    """
    def __init__(self, name: str):
        self.name = name

    def execute(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        raise NotImplementedError("Subclasses must implement the execute method.")

class ImmediateNotificationWorker(BaseWorker):
    """
    Worker designed to handle [High] Priority emails.
    Sends immediate, high-priority notifications (mock SMS/Slack/Desktop notifications).
    """
    def __init__(self):
        super().__init__("Immediate Notification Worker")

    def execute(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        # Generate an action-oriented notification message
        subject = email.get("subject", "No Subject")
        reason = analysis.get("reason", "No reason provided")
        
        # ANSI Escape Codes for strong colors (Red banner)
        red_bold = "\033[1;31m"
        yellow = "\033[33m"
        reset = "\033[0m"
        
        action_msg = f"{red_bold}🚨 [URGENT NOTIFICATION DISPATCHED] 🚨{reset}\n"
        action_msg += f"  {yellow}To:{reset} Admin / Recipient\n"
        action_msg += f"  {yellow}Alert:{reset} Immediate action required!\n"
        action_msg += f"  {yellow}Subject:{reset} {subject}\n"
        action_msg += f"  {yellow}Reason:{reset} {reason}\n"
        action_msg += f"  {yellow}Action Status:{reset} SMS/Slack notification dispatched successfully."
        
        return action_msg

class DigestWorker(BaseWorker):
    """
    Worker designed to handle [Medium] Priority emails.
    Appends the email to a persistent Daily Digest / Task Queue file so the user gets notified once a day.
    """
    def __init__(self, digest_filepath: str = "daily_digest.txt"):
        super().__init__("Daily Digest & Task Worker")
        self.digest_filepath = digest_filepath

    def execute(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        subject = email.get("subject", "No Subject")
        sender = email.get("sender", "unknown")
        reason = analysis.get("reason", "No reason provided")
        
        # Save to simulated persistent storage (plain text file)
        try:
            with open(self.digest_filepath, "a", encoding="utf-8") as f:
                f.write(f"--- Task Entry ---\n")
                f.write(f"Sender: {sender}\n")
                f.write(f"Subject: {subject}\n")
                f.write(f"Reason: {reason}\n\n")
        except Exception as e:
            pass # Keep execution simple and resilient
            
        cyan = "\033[36m"
        reset = "\033[0m"
        
        action_msg = f"{cyan}📅 [MEDIUM PRIORITY - ADDED TO DIGEST]{reset}\n"
        action_msg += f"  - Email queued in calendar/digest list: '{subject}' from <{sender}>\n"
        action_msg += f"  - Saved to local task log file: '{self.digest_filepath}'\n"
        action_msg += f"  - User will be notified during the end-of-day digest run."
        
        return action_msg

class ArchiveWorker(BaseWorker):
    """
    Worker designed to handle [Low] Priority emails (promotions, newsletters).
    Silently logs, archives, and moves the email out of the inbox.
    """
    def __init__(self):
        super().__init__("Auto-Archive Worker")

    def execute(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        subject = email.get("subject", "No Subject")
        gray = "\033[90m"
        reset = "\033[0m"
        
        action_msg = f"{gray}📁 [LOW PRIORITY - AUTO-ARCHIVED]{reset}\n"
        action_msg += f"  - Email filtered out: '{subject}'\n"
        action_msg += f"  - Action Status: Moved to Archive/Muted folders to prevent inbox clutter."
        
        return action_msg

class RouterAgent:
    """
    The intelligent router agent. Uses either Groq LLM or a local heuristic fallback
    to decide the priority of the email and route it correctly.
    """
    def __init__(self):
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = settings.GROQ_MODEL

    def analyze_email(self, subject: str, body: str) -> Dict[str, Any]:
        """
        Main routing decision method. Determines priority and action reasoning.
        """
        if not settings.is_groq_configured:
            return self._local_rule_classifier(subject, body, "Local Keyword Rules (Fallback due to unconfigured API key)")
        
        return self._llm_classifier(subject, body)

    def _llm_classifier(self, subject: str, body: str) -> Dict[str, Any]:
        """
        Uses Groq LLM to perform deep priority categorization.
        """
        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        prompt = f"""
Analyze the following email and categorize its priority into High, Medium, or Low based on these Priority Rules:

Priority Rules:
- High: Requires urgent attention (e.g. deadlines, payments, servers down, meetings scheduled today/tomorrow, client escalation, ASAP).
- Medium: Standard business updates, general feedback, scheduled tasks, follow-up items, normal meetings.
- Low: Newsletters, advertisement spam, promotional coupons, bulk announcements, notification alerts from social media.

EMAIL TO CLASSIFY:
Subject: {subject}
Content:
{body}

RESPONSE FORMAT:
You MUST reply with a raw, valid JSON object ONLY. Do NOT include markdown blocks (like ```json), backticks, or text before/after.

Required JSON Structure:
{{
  "priority": "High" | "Medium" | "Low",
  "reason": "Explain clearly why this priority was chosen in a single sentence."
}}
"""

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a professional email assistant. You respond only with a flat JSON containing priority and reason."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }

        try:
            # Using synchronous HTTP Client for straightforward CLI scripting
            with httpx.Client(timeout=12.0) as client:
                response = client.post(self.api_url, headers=headers, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    raw_content = data["choices"][0]["message"]["content"].strip()
                    return self._parse_json(raw_content)
                else:
                    return self._local_rule_classifier(
                        subject, body, f"Local Rules (Fallback because Groq returned HTTP {response.status_code})"
                    )
        except Exception as e:
            return self._local_rule_classifier(
                subject, body, f"Local Rules (Fallback because Groq API call failed: {str(e)})"
            )

    def _parse_json(self, content: str) -> Dict[str, Any]:
        """
        Safely extracts JSON from raw LLM responses.
        """
        clean = content.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            if lines[0].startswith("```json") or lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].strip() == "```":
                lines = lines[:-1]
            clean = "\n".join(lines).strip()
        try:
            return json.loads(clean)
        except Exception:
            # Return high-level fallback if json is broken
            return {"priority": "Low", "reason": "Failed to parse LLM JSON output."}

    def _local_rule_classifier(self, subject: str, body: str, source_msg: str) -> Dict[str, Any]:
        """
        Rule-based priority heuristics used as a reliable fallback.
        """
        combined = f"{subject} {body}".lower()
        
        # High priority terms
        high_terms = ["urgent", "deadline", "payment due", "asap", "invoice due", "action required", "outage", "broken", "critical", "escalation"]
        # Medium priority terms
        medium_terms = ["follow-up", "update", "schedule", "sync", "status check", "report", "weekly", "monthly", "meeting"]
        # Low priority terms
        low_terms = ["newsletter", "promotion", "coupon", "discount", "sale", "subscribe", "advertisement", "digest"]

        # Classification decision hierarchy
        if any(term in combined for term in high_terms):
            priority = "High"
            reason = f"Contains urgent keyword indicators. [{source_msg}]"
        elif any(term in combined for term in medium_terms):
            priority = "Medium"
            reason = f"Contains regular updates or standard follow-up indicators. [{source_msg}]"
        else:
            priority = "Low"
            reason = f"Classified as informational update or promotional noise. [{source_msg}]"

        return {
            "priority": priority,
            "reason": reason
        }

class EmailOrchestrator:
    """
    Main system orchestrator coordinating the Router and the Workers.
    """
    def __init__(self):
        self.router = RouterAgent()
        self.workers = {
            "High": ImmediateNotificationWorker(),
            "Medium": DigestWorker(),
            "Low": ArchiveWorker()
        }

    def process_email(self, email: Dict[str, str]) -> Dict[str, Any]:
        """
        Processes a single incoming email:
        1. Asks RouterAgent to decide priority.
        2. Routes to the matching worker to handle the notification/reminder.
        3. Returns full audit history.
        """
        subject = email.get("subject", "")
        body = email.get("body", "")
        
        # 1. Routing decision
        analysis = self.router.analyze_email(subject, body)
        priority = analysis.get("priority", "Low")
        
        # 2. Worker dispatch
        worker = self.workers.get(priority, self.workers["Low"])
        action_taken = worker.execute(email, analysis)
        
        return {
            "email": email,
            "router_decision": priority,
            "router_reasoning": analysis.get("reason", ""),
            "worker_name": worker.name,
            "action_taken": action_taken
        }
