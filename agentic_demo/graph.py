from langgraph.graph import StateGraph, END
from models import AgentState
from agents.extractor import extractor_agent
from agents.invoice import invoice_agent
from agents.contract import contract_agent
from agents.validator import validator_agent
from agents.risk import risk_agent
from agents.summary import summary_agent

def create_graph():
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("extractor", extractor_agent)
    workflow.add_node("invoice", invoice_agent)
    workflow.add_node("contract", contract_agent)
    workflow.add_node("validator", validator_agent)
    workflow.add_node("risk", risk_agent)
    workflow.add_node("summary", summary_agent)
    
    # Add edges
    workflow.set_entry_point("extractor")
    workflow.add_edge("extractor", "invoice")
    workflow.add_edge("invoice", "contract")
    workflow.add_edge("contract", "validator")
    workflow.add_edge("validator", "risk")
    workflow.add_edge("risk", "summary")
    workflow.add_edge("summary", END)
    
    return workflow.compile()
