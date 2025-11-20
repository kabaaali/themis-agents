from models import AgentState
from utils import get_llm
from langchain_core.messages import SystemMessage, HumanMessage
import json

def extractor_agent(state: AgentState) -> AgentState:
    print("Extractor Agent started...")
    llm = get_llm()
    raw_input = state.get("raw_input", "")
    
    prompt = f"""
    Extract the following fields from the invoice text. Be VERY PRECISE with the vendor name.
    
    Fields to extract:
    - invoice_number: The invoice or reference number
    - vendor_name: The EXACT FULL LEGAL NAME of the company/vendor providing the service (usually at the top of the invoice)
    - invoice_date: The invoice date in YYYY-MM-DD format
    - total_amount: The total amount as a number (no currency symbols)
    - line_items: List of items with description and amount
    
    IMPORTANT for vendor_name:
    - Extract the COMPLETE company name exactly as written
    - Include "Corp", "Inc", "LLC", "Ltd" etc. if present
    - Do NOT abbreviate or shorten the name
    - Example: "Digital Nexus Solutions Corp" not "Digital Nexus"
    
    Return ONLY valid JSON with these exact keys:
    {{
      "invoice_number": "...",
      "vendor_name": "...",
      "invoice_date": "YYYY-MM-DD",
      "total_amount": 0.0,
      "line_items": [...]
    }}
    
    Invoice Text:
    {raw_input}
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        # Basic cleanup for json
        if content.startswith("```json"):
            content = content.split("```json")[1].split("```")[0]
        elif content.startswith("```"):
            content = content.split("```")[1].split("```")[0]
            
        extracted = json.loads(content)
        state["extracted_data"] = extracted
        state["messages"].append("Extractor: Successfully extracted data from invoice.")
    except Exception as e:
        state["messages"].append(f"Extractor: Failed to extract data. Error: {str(e)}")
        state["extracted_data"] = {}
        
    return state
