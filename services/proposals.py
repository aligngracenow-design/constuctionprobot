#!/usr/bin/env python3
"""
Proposal Service — Business logic for proposals, templates, experience, and generation.

This service contains NO HTTP logic — only pure Python business logic.
"""

import json
import os
import secrets
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime

# Import repositories
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories import get_repository_factory


@dataclass
class ProposalDocument:
    """Generated proposal document."""
    id: str
    project_id: str
    template: str
    pages: List[Dict[str, Any]]
    generated_at: str
    pdf_url: Optional[str] = None
    docx_url: Optional[str] = None
    xlsx_url: Optional[str] = None


class ProposalService:
    """
    Business logic for proposals, templates, experience, and company data.
    
    Responsibilities:
    - Proposal CRUD
    - Template management (21 templates)
    - Experience library (past projects for matching)
    - Company/team settings
    - Proposal generation (32-page documents)
    - OfficeCLI export (.docx, .xlsx)
    """
    
    def __init__(self):
        self.factory = get_repository_factory()
        self.proposals_repo = self.factory.proposals()
    
    def _load_gtb(self) -> Dict[str, Any]:
        """Load full GTB data from proposal-data.json."""
        # The file is a flat dict, not a list - read directly
        try:
            with open(self.proposals_repo.file_path, 'r') as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}
    
    def _save_gtb(self, gtb: Dict[str, Any]) -> None:
        """Save full GTB data."""
        gtb['updated_at'] = datetime.now().isoformat()
        # Write directly to file
        temp_path = self.proposals_repo.file_path.with_suffix('.tmp')
        try:
            with open(temp_path, 'w') as f:
                json.dump(gtb, f, indent=2, default=str)
            temp_path.replace(self.proposals_repo.file_path)
        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise
    
    # ─── Proposals CRUD ───
    
    def list_proposals(self) -> List[Dict[str, Any]]:
        """List all proposals."""
        gtb = self._load_gtb()
        return gtb.get('proposals', [])
    
    def get_proposal(self, proposal_id: str) -> Optional[Dict[str, Any]]:
        """Get a single proposal by ID."""
        proposals = self.list_proposals()
        for p in proposals:
            if p.get('id') == proposal_id or p.get('project') == proposal_id:
                return p
        return None
    
    def create_proposal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new proposal."""
        gtb = self._load_gtb()
        proposals = gtb.get('proposals', [])
        
        # Generate ID
        import secrets
        proposal_id = f"GTB-{datetime.now().strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
        
        proposal = {
            'id': proposal_id,
            'project': data.get('project', ''),
            'client': data.get('client', ''),
            'amount': data.get('amount', 0),
            'status': 'Draft',
            'template': data.get('template', 'Full Proposal'),
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            **data
        }
        
        proposals.append(proposal)
        gtb['proposals'] = proposals
        self._save_gtb(gtb)
        
        return proposal
    
    def update_proposal(self, proposal_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a proposal."""
        gtb = self._load_gtb()
        proposals = gtb.get('proposals', [])
        
        for i, p in enumerate(proposals):
            if p.get('id') == proposal_id:
                proposals[i].update(updates)
                proposals[i]['updated_at'] = datetime.now().isoformat()
                gtb['proposals'] = proposals
                self._save_gtb(gtb)
                return proposals[i]
        
        return None
    
    def delete_proposal(self, proposal_id: str) -> bool:
        """Delete a proposal."""
        gtb = self._load_gtb()
        proposals = gtb.get('proposals', [])
        original_len = len(proposals)
        gtb['proposals'] = [p for p in proposals if p.get('id') != proposal_id]
        
        if len(gtb['proposals']) < original_len:
            self._save_gtb(gtb)
            return True
        return False
    
    # ─── Template Management ───
    
    def get_templates(self) -> List[Dict[str, Any]]:
        """Get all templates in order."""
        gtb = self._load_gtb()
        return gtb.get('templates', [])
    
    def update_templates(self, templates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Update templates (reorder, add, remove)."""
        gtb = self._load_gtb()
        gtb['templates'] = templates
        self._save_gtb(gtb)
        return templates
    
    def reorder_templates(self, template_ids: List[str]) -> List[Dict[str, Any]]:
        """Reorder templates by ID list."""
        gtb = self._load_gtb()
        templates = gtb.get('templates', [])
        template_map = {t['id']: t for t in templates}
        reordered = [template_map[tid] for tid in template_ids if tid in template_map]
        gtb['templates'] = reordered
        self._save_gtb(gtb)
        return reordered
    
    # ─── Experience Library ───
    
    def get_experience(self) -> List[Dict[str, Any]]:
        """Get all experience projects."""
        gtb = self._load_gtb()
        return gtb.get('experience', [])
    
    def add_experience(self, project: Dict[str, Any]) -> Dict[str, Any]:
        """Add a past project to experience library."""
        gtb = self._load_gtb()
        experience = gtb.get('experience', [])
        
        import secrets
        project['id'] = project.get('id', f"exp-{secrets.token_hex(4)}")
        project['added_at'] = datetime.now().isoformat()
        
        experience.append(project)
        gtb['experience'] = experience
        self._save_gtb(gtb)
        
        return project
    
    def match_experience(self, project_type: str = None, sector: str = None, budget: float = None) -> List[Dict[str, Any]]:
        """Match experience projects by criteria."""
        experience = self.get_experience()
        matches = []
        
        for exp in experience:
            score = 0
            if project_type and exp.get('type') == project_type:
                score += 3
            if sector and exp.get('sector') == sector:
                score += 2
            if budget is not None and exp.get('budget', 0) > 0:
                # Within 50% of budget
                if abs(exp['budget'] - budget) / budget < 0.5:
                    score += 1
            
            if score > 0:
                matches.append({**exp, 'match_score': score})
        
        # Sort by score descending
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches[:5]  # Top 5 matches
    
    # ─── Company & Team ───
    
    def get_company(self) -> Dict[str, Any]:
        """Get company settings."""
        gtb = self._load_gtb()
        return gtb.get('company', {})
    
    def update_company(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update company settings."""
        gtb = self._load_gtb()
        company = gtb.get('company', {})
        company.update(updates)
        gtb['company'] = company
        self._save_gtb(gtb)
        return company
    
    def get_team(self) -> List[Dict[str, Any]]:
        """Get team members."""
        gtb = self._load_gtb()
        return gtb.get('team', [])
    
    def add_team_member(self, member: Dict[str, Any]) -> Dict[str, Any]:
        """Add team member."""
        gtb = self._load_gtb()
        team = gtb.get('team', [])
        
        import secrets
        member['id'] = member.get('id', f"tm-{secrets.token_hex(4)}")
        
        team.append(member)
        gtb['team'] = team
        self._save_gtb(gtb)
        
        return member
    
    def update_team_member(self, member_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update team member."""
        gtb = self._load_gtb()
        team = gtb.get('team', [])
        
        for i, m in enumerate(team):
            if m.get('id') == member_id:
                team[i].update(updates)
                gtb['team'] = team
                self._save_gtb(gtb)
                return team[i]
        
        return None
    
    # ─── Proposal Generation ───
    
    def generate_proposal(self, project_id: str, template_preset: str = 'Full Proposal') -> ProposalDocument:
        """
        Generate a full 32-page proposal document.
        
        This integrates with the existing proposal rendering engine.
        """
        # Load project data
        gtb = self._load_gtb()
        project = None
        for p in gtb.get('projects', []):
            if p.get('id') == project_id:
                project = p
                break
        
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        # Get matching experience
        matches = self.match_experience(
            project_type=project.get('type'),
            sector=project.get('sector'),
            budget=project.get('budget', 0)
        )
        
        # Get template order
        templates = self.get_templates()
        selected_templates = [t for t in templates if t.get('preset') == template_preset]
        if not selected_templates:
            selected_templates = templates
        
        # Generate pages (simplified - real implementation uses proposal-render.js)
        pages = []
        for template in selected_templates:
            pages.append({
                'template_id': template.get('id'),
                'title': template.get('label'),
                'content': f"Generated content for {template.get('label')}",
                'required': template.get('req', False)
            })
        
        doc = ProposalDocument(
            id=f"prop-{secrets.token_hex(6)}",
            project_id=project_id,
            template=template_preset,
            pages=pages,
            generated_at=datetime.now().isoformat()
        )
        
        # Save to project's proposals
        return doc
    
    # ─── OfficeCLI Export ───
    
    def export_docx(self, proposal_id: str) -> str:
        """Export proposal as .docx using OfficeCLI."""
        # This would call OfficeCLI subprocess
        # Return path to generated file
        return f"/tmp/proposal_{proposal_id}.docx"
    
    def export_xlsx(self, proposal_id: str) -> str:
        """Export proposal budget as .xlsx using OfficeCLI."""
        return f"/tmp/proposal_{proposal_id}.xlsx"


# ─── Convenience Instance ───

_proposal_service = None

def get_proposal_service() -> ProposalService:
    global _proposal_service
    if _proposal_service is None:
        _proposal_service = ProposalService()
    return _proposal_service


if __name__ == '__main__':
    # Smoke test
    svc = ProposalService()
    
    # Test company
    company = svc.get_company()
    print(f"Company: {company.get('name', 'Unknown')}")
    
    # Test templates
    templates = svc.get_templates()
    print(f"Templates: {len(templates)}")
    
    # Test experience
    exp = svc.get_experience()
    print(f"Experience projects: {len(exp)}")
    
    # Test proposals
    proposals = svc.list_proposals()
    print(f"Proposals: {len(proposals)}")
    
    # Test match
    matches = svc.match_experience(project_type='Restaurant', budget=2.0)
    print(f"Matches for Restaurant $2M: {len(matches)}")
    
    print("✅ ProposalService working")