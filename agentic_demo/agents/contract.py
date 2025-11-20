from models import AgentState
from utils import get_llm
from contract_store import get_contract_graph

def contract_agent(state: AgentState) -> AgentState:
    """
    Validate invoice against stored contracts in the knowledge graph.
    """
    data = state.get("extracted_data", {})
    vendor = data.get("vendor_name", "Unknown")
    amount = data.get("total_amount", 0)
    date = data.get("invoice_date", "2024-01-01")
    
    # Get the contract graph
    graph = get_contract_graph()
    
    # Debug logging
    print(f"Contract Agent Debug:")
    print(f"  - Extracted vendor: '{vendor}'")
    print(f"  - Amount: {amount}")
    print(f"  - Date: {date}")
    print(f"  - Contracts in graph: {list(graph.contracts.keys())}")
    
    # Check compliance
    is_compliant, reason = graph.is_compliant(vendor, amount, date)
    
    print(f"  - Compliance result: {is_compliant}")
    print(f"  - Reason: {reason}")
    
    if is_compliant:
        state["contract_status"] = "COMPLIANT"
        state["messages"].append(f"Contract Agent: ✓ {reason}")
    else:
        state["contract_status"] = "NON_COMPLIANT"
        state["messages"].append(f"Contract Agent: ✗ {reason}")
    
    return state
