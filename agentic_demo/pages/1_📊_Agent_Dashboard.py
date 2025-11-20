import streamlit as st
import json

st.set_page_config(page_title="Agent Dashboard", layout="wide", page_icon="📊")

st.title("📊 Agent Workflow Dashboard")
st.markdown("### Real-time monitoring of agentic invoice processing")

# Check if we have processing results in session state
if 'last_processing_result' not in st.session_state or st.session_state.last_processing_result is None:
    st.info("👈 Process an invoice on the main page to see the agent dashboard here!")
    st.stop()

final_state = st.session_state.last_processing_result

# Agent Status Dashboard
st.markdown("## 🎯 Agent Status Overview")

# Determine agent statuses based on state
agent_statuses = {
    "Data Extraction": {
        "status": "success" if final_state.get("extracted_data") else "error",
        "message": "Successfully extracted invoice data" if final_state.get("extracted_data") else "Failed to extract data",
        "details": final_state.get("extracted_data", {}),
        "icon": "📄"
    },
    "Invoice Validation": {
        "status": "success" if final_state.get("invoice_status") == "VALID" else "warning" if final_state.get("invoice_status") == "PENDING" else "error",
        "message": f"Status: {final_state.get('invoice_status', 'UNKNOWN')}",
        "details": {"status": final_state.get("invoice_status", "UNKNOWN")},
        "icon": "✓"
    },
    "Contract Compliance": {
        "status": "success" if final_state.get("contract_status") == "COMPLIANT" else "error",
        "message": f"Status: {final_state.get('contract_status', 'UNKNOWN')}",
        "details": {"status": final_state.get("contract_status", "UNKNOWN")},
        "icon": "📋"
    },
    "Transaction Validation": {
        "status": "success" if not final_state.get("validation_results") else "warning",
        "message": f"Found {len(final_state.get('validation_results', []))} issues",
        "details": {"issues": final_state.get("validation_results", [])},
        "icon": "🔍"
    },
    "Risk Assessment": {
        "status": "success" if final_state.get("risk_score", 0) < 30 else "warning" if final_state.get("risk_score", 0) < 60 else "error",
        "message": f"Risk Score: {final_state.get('risk_score', 0)}/100",
        "details": {"score": final_state.get("risk_score", 0)},
        "icon": "⚠️"
    },
    "Summary Generation": {
        "status": "success" if final_state.get("final_summary") else "error",
        "message": "Report generated",
        "details": {"summary": final_state.get("final_summary", "")},
        "icon": "📝"
    }
}

# Display status cards in a grid
cols = st.columns(3)
for idx, (agent_name, info) in enumerate(agent_statuses.items()):
    with cols[idx % 3]:
        # Color coding
        if info["status"] == "success":
            color = "🟢"
            bg_color = "#d4edda"
            border_color = "#28a745"
        elif info["status"] == "warning":
            color = "🟡"
            bg_color = "#fff3cd"
            border_color = "#ffc107"
        else:
            color = "🔴"
            bg_color = "#f8d7da"
            border_color = "#dc3545"
        
        st.markdown(f"""
        <div style="padding: 15px; border-radius: 10px; background-color: {bg_color}; 
                    border-left: 5px solid {border_color}; margin-bottom: 15px; min-height: 120px;">
            <h3 style="margin: 0 0 10px 0;">{color} {info['icon']} {agent_name}</h3>
            <p style="margin: 0; font-size: 14px;">{info['message']}</p>
        </div>
        """, unsafe_allow_html=True)

st.divider()

# Detailed Agent Reports
st.markdown("## 📋 Detailed Agent Reports")

for agent_name, info in agent_statuses.items():
    with st.expander(f"{info['icon']} {agent_name} - Click to view details"):
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(f"**Status:** {info['status'].upper()}")
            st.markdown(f"**Message:** {info['message']}")
        
        with col2:
            st.markdown("**Output Data:**")
            st.json(info["details"])

st.divider()

# Processing Timeline
st.markdown("## ⏱️ Processing Timeline")

if "messages" in final_state:
    for idx, msg in enumerate(final_state["messages"], 1):
        st.markdown(f"{idx}. {msg}")

st.divider()

# Summary Section
st.markdown("## 📊 Final Results")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Extracted Data")
    st.json(final_state.get("extracted_data", {}))

with col2:
    st.markdown("### Risk Assessment")
    score = final_state.get("risk_score", 0)
    if score < 30:
        st.success(f"**Risk Score:** {score}/100 - Low Risk ✅")
    elif score < 60:
        st.warning(f"**Risk Score:** {score}/100 - Medium Risk ⚠️")
    else:
        st.error(f"**Risk Score:** {score}/100 - High Risk 🚨")

st.markdown("### Final Summary")
st.markdown(final_state.get("final_summary", "No summary available"))

# Download report button
if st.button("📥 Download Full Report"):
    report = json.dumps(final_state, indent=2)
    st.download_button(
        label="Download JSON Report",
        data=report,
        file_name="invoice_processing_report.json",
        mime="application/json"
    )
