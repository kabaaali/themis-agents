from models import AgentState
from utils import get_llm

def validator_agent(state: AgentState) -> AgentState:
    data = state.get("extracted_data", {})
    line_items = data.get("line_items", [])
    validation_results = []
    
    llm = get_llm()
    
    prompt = f"""
    You are a Transaction Validator Agent.
    Review the line items for any anomalies, excessive costs, or suspicious descriptions.
    
    Line Items:
    {line_items}
    
    Rules:
    1. Flag any item over $2000 as a WARNING.
    2. Flag any vague descriptions (e.g. "Misc", "Services") as WARNING.
    3. Mark others as PASS.
    
    Return a JSON list of strings, e.g. ["PASS: Item X...", "WARNING: Item Y..."].
    Respond ONLY with JSON.
    """
    
    try:
        from langchain_core.messages import HumanMessage
        import json
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        if content.startswith("```json"):
            content = content.split("```json")[1].split("```")[0]
        elif content.startswith("```"):
            content = content.split("```")[1].split("```")[0]
            
        validation_results = json.loads(content)
        state["validation_results"] = validation_results
        state["messages"].append("Validator Agent: Completed AI validation.")
    except Exception as e:
        state["validation_results"] = ["ERROR: Validation failed"]
        state["messages"].append(f"Validator Agent: Error: {str(e)}")
    return state
