from models import AgentState

def risk_agent(state: AgentState) -> AgentState:
    invoice_status = state.get("invoice_status", "UNKNOWN")
    contract_status = state.get("contract_status", "UNKNOWN")
    validation_results = state.get("validation_results", [])
    
    risk_score = 0.0
    
    if invoice_status != "VALID":
        risk_score += 50.0
    
    if contract_status != "COMPLIANT":
        risk_score += 30.0
        
    # Check for warnings in validation
    warnings = [res for res in validation_results if "WARNING" in res]
    risk_score += len(warnings) * 10.0
    
    state["risk_score"] = min(risk_score, 100.0)
    state["messages"].append(f"Risk Agent: Calculated risk score: {state['risk_score']}")
    return state
