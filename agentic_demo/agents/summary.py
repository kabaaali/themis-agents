from models import AgentState
from utils import get_llm
from langchain_core.messages import HumanMessage

def summary_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    
    prompt = f"""
    Generate a concise summary report for the invoice processing.
    
    Data:
    - Extracted: {state['extracted_data']}
    - Invoice Status: {state['invoice_status']}
    - Contract Status: {state['contract_status']}
    - Validation Results: {state['validation_results']}
    - Risk Score: {state['risk_score']}
    
    Provide a recommendation (Approve/Reject/Review) based on the risk score.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        state["final_summary"] = response.content
        state["messages"].append("Summary Agent: Generated final report.")
    except Exception as e:
        state["messages"].append(f"Summary Agent: Failed to generate summary. Error: {str(e)}")
        
    return state
