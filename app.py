import os
import streamlit as st
from agents import EmailOrchestrator
from config import settings

# Page Configuration - Premium Dark/Light Harmonious Design
st.set_page_config(
    page_title="Aether Email Agent Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for glassmorphism and beautiful cards
st.markdown("""
<style>
    .reportview-container {
        background: #0f1116;
    }
    .main-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #a855f7 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .custom-card {
        background-color: #1e293b;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #334155;
        margin-bottom: 1rem;
    }
    .badge-high {
        background-color: #ef4444;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-weight: bold;
        font-size: 0.9rem;
    }
    .badge-medium {
        background-color: #06b6d4;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-weight: bold;
        font-size: 0.9rem;
    }
    .badge-low {
        background-color: #10b981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-weight: bold;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Orchestrator and store in session state
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = EmailOrchestrator()

orchestrator = st.session_state.orchestrator

# Sidebar Setup
with st.sidebar:
    st.image("https://img.icons8.com/gradient/100/artificial-intelligence.png", width=70)
    st.markdown("### **Aether Email Agent**")
    st.markdown("An implementation of the **Router-Worker** Agentic Systems Design Pattern.")
    st.markdown("---")
    
    # System Status / Backend Config Indicator
    st.markdown("#### **System Backend Status**")
    if settings.is_groq_configured:
        st.success("📡 Groq LLM API Online")
        st.info(f"**Model:** {settings.GROQ_MODEL}")
    else:
        st.warning("⚠️ Local Heuristic Engine")
        st.caption("No valid Groq API Key found. Running in offline rule-based routing mode.")
        
    st.markdown("---")
    st.markdown("#### **About the Router-Worker Pattern**")
    st.caption(
        "A central **Router Agent** analyzes the incoming content and dynamically decides "
        "which specialized **Worker Agent** (Immediate Alert, Task Digest, or Auto-Archive) "
        "is best suited to process the email based on its intent and urgency."
    )

# Main Page Header
st.markdown('<div class="main-title">⚡ Aether Priority Email Agent Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Intelligent Router-Worker Agentic Design Pattern for Priority Reminders</div>', unsafe_allow_html=True)

# Tab Layout
tab1, tab2, tab3 = st.tabs(["✉️ Single Email Analysis", "📊 Batch Simulation", "📁 Saved Daily Digest"])

# --- TAB 1: SINGLE EMAIL ANALYSIS ---
with tab1:
    st.markdown("### **Analyze & Route custom email**")
    st.write("Input custom message details to observe the Router Agent classify priority and delegate tasks to Workers.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        with st.form("email_form"):
            sender_input = st.text_input("Sender Email", placeholder="manager@company.com", value="client-relations@enterprise.com")
            subject_input = st.text_input("Email Subject", placeholder="e.g. Urgent server bug / Quick question", value="URGENT: Request to reschedule project kickoff due tomorrow")
            body_input = st.text_area("Email Body Content", height=150, placeholder="Type the email content here...", value="Hi, we encountered a major conflict and need to reschedule the project kickoff scheduled for tomorrow. Please confirm ASAP as stakeholders are waiting.")
            
            submit_btn = st.form_submit_button("🚀 Analyze & Route Email")
            
    with col2:
        st.markdown("#### **Agent Routing Execution Trace**")
        if submit_btn:
            if not subject_input or not body_input:
                st.error("Subject and Body are required to run routing analysis.")
            else:
                email = {
                    "sender": sender_input,
                    "subject": subject_input,
                    "body": body_input
                }
                
                with st.spinner("Router Agent is analyzing priority..."):
                    result = orchestrator.process_email(email)
                
                # Visual Priority Header
                prio = result["router_decision"]
                if prio == "High":
                    st.markdown('<h3>Priority Status: <span class="badge-high">🔴 HIGH PRIORITY</span></h3>', unsafe_allow_html=True)
                    st.toast("🚨 Immediate Notification Dispatched!", icon="🚨")
                elif prio == "Medium":
                    st.markdown('<h3>Priority Status: <span class="badge-medium">🔵 MEDIUM PRIORITY</span></h3>', unsafe_allow_html=True)
                    st.toast("📅 Email queued in Daily Digest.", icon="📅")
                else:
                    st.markdown('<h3>Priority Status: <span class="badge-low">🟢 LOW PRIORITY</span></h3>', unsafe_allow_html=True)
                    st.toast("📁 Email auto-archived.", icon="📁")
                
                # Display Trace
                st.markdown(f"**🧠 Router Reasoning:**")
                st.info(result["router_reasoning"])
                
                st.markdown(f"**⚙️ Worker Delegated:** `{result['worker_name']}`")
                
                st.markdown("**📋 Worker Execution Output:**")
                # Format ANSI console output to standard streamlit printouts (strip ANSI colors for web UI)
                raw_action = result["action_taken"]
                clean_action = raw_action.replace("\033[1;31m", "").replace("\033[33m", "").replace("\033[0m", "").replace("\033[36m", "").replace("\033[90m", "").replace("\033[1m", "")
                st.code(clean_action, language="text")
        else:
            st.info("Submit an email on the left to see the step-by-step Agentic Router execution logs.")

# --- TAB 2: BATCH SIMULATION ---
with tab2:
    st.markdown("### **Batch Email Simulation Pipeline**")
    st.write("Demonstrate the complete Router-Worker system by sending a batch of 3 mock emails representing High, Medium, and Low priorities.")
    
    mock_list = [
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
    
    if st.button("⚡ Run Batch Simulation"):
        for i, mock_email in enumerate(mock_list, start=1):
            with st.expander(f"✉️ Email #{i}: {mock_email['subject']}", expanded=True):
                col_em_1, col_em_2 = st.columns([1, 1.2])
                
                with col_em_1:
                    st.write(f"**From:** `{mock_email['sender']}`")
                    st.write(f"**Content:** {mock_email['body']}")
                
                with col_em_2:
                    result = orchestrator.process_email(mock_email)
                    prio = result["router_decision"]
                    
                    if prio == "High":
                        st.markdown('<span class="badge-high">🔴 HIGH PRIORITY</span>', unsafe_allow_html=True)
                    elif prio == "Medium":
                        st.markdown('<span class="badge-medium">🔵 MEDIUM PRIORITY</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="badge-low">🟢 LOW PRIORITY</span>', unsafe_allow_html=True)
                    
                    st.markdown(f"**Reason:** {result['router_reasoning']}")
                    st.markdown(f"**Delegated to:** `{result['worker_name']}`")
                    
                    raw_action = result["action_taken"]
                    clean_action = raw_action.replace("\033[1;31m", "").replace("\033[33m", "").replace("\033[0m", "").replace("\033[36m", "").replace("\033[90m", "").replace("\033[1m", "")
                    st.code(clean_action, language="text")

# --- TAB 3: SAVED DAILY DIGEST ---
with tab3:
    st.markdown("### **Daily Digest Log Storage**")
    st.write("Below are the current tasks registered by the **Daily Digest & Task Worker** (Medium Priority) in the local storage file (`daily_digest.txt`).")
    
    if st.button("🔄 Refresh Digest File"):
        st.toast("Refreshed!", icon="🔄")
        
    digest_path = "daily_digest.txt"
    if os.path.exists(digest_path):
        try:
            with open(digest_path, "r", encoding="utf-8") as f:
                content = f.read()
            if content.strip():
                st.code(content, language="text")
            else:
                st.info("The digest file is currently empty. Analyze some Medium Priority emails to add tasks!")
        except Exception as e:
            st.error(f"Could not read digest file: {e}")
    else:
        st.info("No daily digest tasks have been saved yet. Route a Medium-Priority email to generate the file!")
