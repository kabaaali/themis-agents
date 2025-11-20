from models import AgentState

def invoice_agent(state: AgentState) -> AgentState:
    data = state.get("extracted_data", {})
    
    if not data:
        state["invoice_status"] = "FAILED"
        state["messages"].append("Invoice Agent: No data to validate.")
        return state
        
    # Simple logic: Check if total matches sum of line items
    total = data.get("total_amount", 0)
    line_items = data.get("line_items", [])
    calculated_total = sum(item.get("amount", 0) for item in line_items)
    
    if abs(total - calculated_total) < 0.01:
        state["invoice_status"] = "VALID"
        state["messages"].append(f"Invoice Agent: Invoice is valid. Total {total} matches line items.")
    else:
        state["invoice_status"] = "INVALID"
        state["messages"].append(f"Invoice Agent: Discrepancy found. Total {total} != Sum {calculated_total}")
        
    return state
