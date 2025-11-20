import json
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class Contract:
    """Represents a contract with a vendor"""
    vendor_name: str
    contract_id: str
    start_date: str
    end_date: str
    max_amount: float
    payment_terms: str
    approved_services: List[str]
    special_conditions: str
    extracted_at: str
    
    def is_valid_on(self, date_str: str) -> bool:
        """Check if contract is valid on a given date"""
        try:
            check_date = datetime.strptime(date_str, "%Y-%m-%d")
            start = datetime.strptime(self.start_date, "%Y-%m-%d")
            end = datetime.strptime(self.end_date, "%Y-%m-%d")
            return start <= check_date <= end
        except:
            return False
    
    def is_amount_compliant(self, amount: float) -> bool:
        """Check if amount is within contract limits"""
        return amount <= self.max_amount

class ContractGraph:
    """Simple in-memory contract knowledge graph"""
    
    def __init__(self):
        self.contracts: Dict[str, Contract] = {}
    
    def add_contract(self, contract: Contract):
        """Add a contract to the graph"""
        # Use vendor name as key (normalize to lowercase)
        key = contract.vendor_name.lower().strip()
        self.contracts[key] = contract
    
    def get_contract(self, vendor_name: str) -> Optional[Contract]:
        """Get contract for a vendor with fuzzy matching"""
        key = vendor_name.lower().strip()
        
        # Try exact match first
        if key in self.contracts:
            return self.contracts[key]
        
        # Try fuzzy matching - find best match
        from difflib import get_close_matches
        matches = get_close_matches(key, self.contracts.keys(), n=1, cutoff=0.6)
        
        if matches:
            print(f"Fuzzy match: '{vendor_name}' matched to '{self.contracts[matches[0]].vendor_name}'")
            return self.contracts[matches[0]]
        
        return None
    
    def is_compliant(self, vendor_name: str, amount: float, date: str) -> tuple[bool, str]:
        """
        Check if an invoice is compliant with the contract
        Returns: (is_compliant, reason)
        """
        contract = self.get_contract(vendor_name)
        
        if not contract:
            # Show available vendors to help debugging
            available = [c.vendor_name for c in self.contracts.values()]
            return False, f"No contract found for vendor '{vendor_name}'. Available vendors: {', '.join(available) if available else 'None'}"
        
        if not contract.is_valid_on(date):
            return False, f"Contract is not valid on {date}. Valid period: {contract.start_date} to {contract.end_date}"
        
        if not contract.is_amount_compliant(amount):
            return False, f"Amount ${amount} exceeds contract maximum of ${contract.max_amount}"
        
        return True, f"Invoice is compliant with contract {contract.contract_id} for {contract.vendor_name}"
    
    def list_contracts(self) -> List[Contract]:
        """List all contracts"""
        return list(self.contracts.values())
    
    def export_to_json(self, filepath: str):
        """Export contracts to JSON file"""
        data = {k: asdict(v) for k, v in self.contracts.items()}
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def import_from_json(self, filepath: str):
        """Import contracts from JSON file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            for key, contract_dict in data.items():
                contract = Contract(**contract_dict)
                self.contracts[key] = contract
        except FileNotFoundError:
            pass  # No existing contracts

# Global contract graph instance
_contract_graph = None

def get_contract_graph() -> ContractGraph:
    """Get the global contract graph instance"""
    global _contract_graph
    if _contract_graph is None:
        _contract_graph = ContractGraph()
        # Try to load from file
        try:
            _contract_graph.import_from_json("contracts.json")
        except:
            pass
    return _contract_graph

def save_contracts():
    """Save contracts to file"""
    graph = get_contract_graph()
    graph.export_to_json("contracts.json")
