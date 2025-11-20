from models import AgentState
from utils import get_llm
from langchain_core.messages import HumanMessage
import json

def msa_extractor_agent(msa_text: str) -> dict:
    """
    Extract contract details from a Master Service Agreement document.
    Returns structured contract data.
    """
    llm = get_llm()
    
    # Use more of the document for better extraction
    text_to_analyze = msa_text[:10000]  # Increased from 3000 to 10000 chars
    
    prompt = f"""
    You are a Contract Analysis Agent. Extract key information from the following Master Service Agreement (MSA).
    
    MSA Document:
    {text_to_analyze}
    
    Extract the following information:
    1. vendor_name: The name of the vendor/supplier (the company providing services)
    2. contract_id: Any contract or agreement reference number
    3. start_date: Contract start date (format: YYYY-MM-DD)
    4. end_date: Contract end date (format: YYYY-MM-DD)
    5. max_amount: Maximum invoice amount allowed per invoice (numeric value only, no currency symbols)
    6. payment_terms: Payment terms (e.g., "Net 30", "Net 60")
    7. approved_services: List of approved services or items
    8. special_conditions: Any special conditions or notes
    
    IMPORTANT: Extract the ACTUAL values from the document. Do not use defaults unless the field is truly not mentioned.
    
    If any field is genuinely not found in the document, use these defaults:
    - contract_id: "NOT_SPECIFIED"
    - start_date: "2024-01-01"
    - end_date: "2025-12-31"
    - max_amount: 5000.0
    - payment_terms: "Net 30"
    - approved_services: ["General Services"]
    - special_conditions: "None specified"
    
    Return ONLY a JSON object with these exact keys. No markdown, no explanation.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        
        # Clean up markdown code blocks if present
        if content.startswith("```json"):
            content = content.split("```json")[1].split("```")[0]
        elif content.startswith("```"):
            content = content.split("```")[1].split("```")[0]
        
        result = json.loads(content)
        
        # Add extraction timestamp
        from datetime import datetime
        result["extracted_at"] = datetime.now().isoformat()
        
        return result
    except Exception as e:
        print(f"MSA Extraction Error: {e}")
        # Return default structure on error
        from datetime import datetime
        return {
            "vendor_name": "Unknown Vendor",
            "contract_id": "ERROR",
            "start_date": "2024-01-01",
            "end_date": "2025-12-31",
            "max_amount": 5000.0,
            "payment_terms": "Net 30",
            "approved_services": ["General Services"],
            "special_conditions": f"Extraction failed: {str(e)}",
            "extracted_at": datetime.now().isoformat()
        }
