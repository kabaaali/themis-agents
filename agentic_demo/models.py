from typing import TypedDict, List, Dict, Optional, Any
from pydantic import BaseModel, Field

class InvoiceData(BaseModel):
    invoice_number: Optional[str] = None
    vendor_name: Optional[str] = None
    date: Optional[str] = None
    total_amount: Optional[float] = None
    line_items: List[Dict[str, Any]] = Field(default_factory=list)

class AgentState(TypedDict):
    raw_input: str
    extracted_data: Dict[str, Any]
    invoice_status: str
    contract_status: str
    validation_results: List[str]
    risk_score: float
    final_summary: str
    messages: List[str]
