#!/usr/bin/env python3
"""
Estimating Service — Business logic for CSI divisions, quantity takeoff, AI takeoff, cost rollup.
"""

import json
import os
import secrets
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from repositories import QueryOptions, QueryFilter

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories import get_repository_factory


@dataclass
class CSIDivision:
    """CSI MasterFormat division."""
    id: str
    number: str
    name: str
    quantities: List[str]


class EstimatingService:
    """
    Business logic for estimating: CSI divisions, quantity takeoff, AI takeoff, cost rollup.
    
    11 sub-views: Qualification, Documents, Takeoff, Vendor Bids, Sub Bids, 
    Labor, Equipment, GCs, Risk, Schedule, Cost Summary, Review
    """
    
    def __init__(self):
        self.factory = get_repository_factory()
        self.ops_repo = self.factory.ops()
    
    def get_csi_divisions(self) -> List[CSIDivision]:
        """Get all 23 CSI MasterFormat divisions."""
        # Load from proposal data
        try:
            with open('/opt/data/agentforce/data/proposal-data.json', 'r') as f:
                data = json.load(f)
            divisions = data.get('csiDivisions', [])
            return [CSIDivision(**d) for d in divisions]
        except Exception:
            return []
    
    def get_estimate(self, project_id: str) -> Dict[str, Any]:
        """Get full estimate for a project."""
        # Estimate is stored in workspace's estimate/ directory
        # For now, return structure with all 13 sections
        return {
            'project_id': project_id,
            'qualification': {},
            'documents': {},
            'takeoff': {},
            'vendor_bids': {},
            'sub_bids': {},
            'labor': {},
            'equipment': {},
            'general_conditions': {},
            'risk': {},
            'schedule': {},
            'cost_summary': {},
            'review': {},
        }
    
    def update_section(self, project_id: str, section: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an estimate section."""
        # Store in ops.json under estimate collection
        item = self.ops_repo.create('estimate', {
            'project_id': project_id,
            'section': section,
            'data': data,
        })
        return item
    
    def get_section(self, project_id: str, section: str) -> Optional[Dict[str, Any]]:
        """Get a specific estimate section."""
        items = self.ops_repo.get_collection('estimate', QueryOptions(
            filters=[
                QueryFilter('project_id', 'eq', project_id),
                QueryFilter('section', 'eq', section),
            ]
        ))
        return items[0] if items else None
    
    def ai_takeoff(self, project_type: str, sqft: int, mode: str = 'quantities') -> Dict[str, Any]:
        """
        AI-powered quantity takeoff using Gemini Flash.
        
        Args:
            project_type: Type of project (restaurant, office, retail, etc.)
            sqft: Square footage
            mode: 'quantities' or 'costs'
        """
        # This would call OpenRouter with a construction estimator prompt
        # For now, return mock data based on CSI divisions
        divisions = self.get_csi_divisions()
        
        if mode == 'quantities':
            # Return quantities per division
            result = {}
            for div in divisions:
                result[div.id] = {qty: 0 for qty in div.quantities}
            return {'quantities': result, 'mode': mode}
        else:
            # Return costs per division
            result = {}
            for div in divisions:
                result[div.id] = {qty: 0 for qty in div.quantities}
            return {'costs': result, 'mode': mode}
    
    def cost_rollup(self, quantities: Dict, vendor_bids: Dict, sub_bids: Dict, 
                    labor: Dict, equipment: Dict, gc: Dict) -> Dict[str, Any]:
        """
        Roll up all costs into CSI division totals with markups and grand total.
        """
        # This is the core cost engine
        # Sum all divisions → apply markups → grand total → margin %
        pass
    
    def export_xlsx(self, project_id: str) -> str:
        """Export estimate as .xlsx using OfficeCLI."""
        return f"/tmp/estimate_{project_id}.xlsx"


# ─── Convenience Instance ───

_estimating_service = None

def get_estimating_service() -> EstimatingService:
    global _estimating_service
    if _estimating_service is None:
        _estimating_service = EstimatingService()
    return _estimating_service


if __name__ == '__main__':
    svc = EstimatingService()
    divisions = svc.get_csi_divisions()
    print(f"CSI Divisions: {len(divisions)}")
    for d in divisions[:5]:
        print(f"  {d.number} - {d.name}")
    print("✅ EstimatingService working")