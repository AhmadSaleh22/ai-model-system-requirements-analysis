"""
Enterprise BRD Template Generator - Matches real-world BRD formats
"""

from datetime import datetime
from typing import List, Dict
from collections import defaultdict


class EnterpriseBRDGenerator:
    """Generate comprehensive BRD with all enterprise sections"""

    def __init__(self):
        self.version = "1.0"

    def generate_comprehensive_brd(
        self,
        extracted_data: Dict,
        processed_requirements: List[Dict] = None
    ) -> str:
        """
        Generate enterprise-grade BRD from extracted PDF data

        Args:
            extracted_data: Data from enhanced PDF extractor
            processed_requirements: Optional ML-processed requirements with classification
        """

        metadata = extracted_data.get('metadata', {})
        stakeholders = extracted_data.get('stakeholders', [])
        glossary = extracted_data.get('glossary', [])
        business_scope = extracted_data.get('business_scope', {})
        change_impact = extracted_data.get('change_impact', {})
        compliance = extracted_data.get('compliance', {})
        requirements = extracted_data.get('requirements', {})
        assumptions_deps = extracted_data.get('assumptions_dependencies', {})
        risks = extracted_data.get('risks', [])

        # Build document
        doc = self._generate_cover_page(metadata)
        doc += self._generate_approval_list(stakeholders)
        doc += self._generate_revision_history(metadata)
        doc += self._generate_glossary(glossary)
        doc += self._generate_change_impact_analysis(change_impact, compliance)
        doc += self._generate_project_context(metadata, business_scope)
        doc += self._generate_business_objectives()
        doc += self._generate_assumptions_dependencies(assumptions_deps)
        doc += self._generate_risks(risks)
        doc += self._generate_business_scope(business_scope)
        doc += self._generate_requirements_catalogue(requirements, processed_requirements)
        doc += self._generate_functional_requirements(requirements, processed_requirements)
        doc += self._generate_non_functional_requirements(requirements, processed_requirements)
        doc += self._generate_appendix()

        return doc

    def _generate_cover_page(self, metadata: Dict) -> str:
        """Generate cover page"""
        return f"""# Business Requirements Document

## {metadata.get('description', 'Project Name')}
### {metadata.get('tdf_id', '')}

---

**Author Name:** {metadata.get('author', 'N/A')}

**Version No:** {metadata.get('version', '1.0')}

**Issue Date:** {metadata.get('issue_date', datetime.now().strftime('%B %d, %Y'))}

**Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}

---

## Approval List

**Disclaimer:** Due to the desire to amend or add new requirements, the business owner must drop the BRD and resubmit a new demand if the business owner refuses to accept the UAT. In this case, the business will have to go through the entire demand process again or Accept the UAT and proceed with the current approved BRD.

The requester should ensure all related stakeholders and business owners are informed and review the raised BRD.

---

"""

    def _generate_approval_list(self, stakeholders: List[Dict]) -> str:
        """Generate stakeholders & approvals table"""
        if not stakeholders:
            return ""

        # Filter out noise (only keep entries with proper names)
        valid_stakeholders = [
            sh for sh in stakeholders
            if len(sh.get('name', '')) < 50 and not sh['name'].startswith('Does')
        ]

        doc = "## Stakeholders & Approvals\n\n"
        doc += "| Roles | Business Name | Department | Approval | Date |\n"
        doc += "|-------|---------------|------------|----------|------|\n"

        for sh in valid_stakeholders:
            role = sh.get('role', '').replace('\n', ' ')
            name = sh.get('name', '').replace('\n', ' ')
            dept = sh.get('department', '').replace('\n', ' ')
            doc += f"| {role} | {name} | {dept} | | |\n"

        doc += "\n---\n\n"
        return doc

    def _generate_revision_history(self, metadata: Dict) -> str:
        """Generate revision history table"""
        return f"""## Revision History

| Version No. | Revision Date | Summary of Change |
|-------------|---------------|-------------------|
| {metadata.get('version', '1.0')} | {metadata.get('issue_date', 'N/A')} | 1st version |

---

"""

    def _generate_glossary(self, glossary: List[Dict]) -> str:
        """Generate glossary of terms"""
        if not glossary:
            return ""

        doc = "## Glossary of Terms\n\n"
        doc += "| Terminology | Description |\n"
        doc += "|-------------|-------------|\n"

        for term in glossary:
            terminology = term.get('term', '').replace('\n', ' ')
            description = term.get('description', '').replace('\n', ' ')
            doc += f"| {terminology} | {description} |\n"

        doc += "\n---\n\n"
        return doc

    def _generate_change_impact_analysis(self, change_impact: Dict, compliance: Dict) -> str:
        """Generate change impact analysis"""
        doc = "## 1. Change Impact Analysis\n\n"

        doc += "### 1.1 Change Overview\n\n"
        doc += "| Field | Description |\n"
        doc += "|-------|-------------|\n"
        doc += f"| Portfolio / Impacted Business Areas | {change_impact.get('business_areas', 'N/A')} |\n"
        doc += f"| Demand Name | {change_impact.get('demand_name', 'N/A')} |\n"
        doc += f"| Change Classification | {change_impact.get('classification', 'Standard Change')} |\n"
        doc += "\n"

        doc += "### 1.2 Compliance & Regulatory\n\n"
        doc += "| Question | Response |\n"
        doc += "|----------|----------|\n"
        doc += f"| Does the change comply with Insurance Authority requirements? | {'Yes' if compliance.get('ia_compliant') else 'No'} |\n"
        doc += f"| Does it require reporting to regulators (IA / CHI)? | {'Yes' if compliance.get('requires_reporting') else 'No'} |\n"
        doc += f"| Are there any other legal or regulatory risks or dependencies? | {'Yes' if compliance.get('legal_risks') else 'No'} |\n"
        doc += "\n"

        if change_impact.get('impacted_channels'):
            doc += "### 1.3 Impacted Channels\n\n"
            for channel in change_impact['impacted_channels']:
                doc += f"- ☑ {channel}\n"
            doc += "\n"

        doc += "---\n\n"
        return doc

    def _generate_project_context(self, metadata: Dict, business_scope: Dict) -> str:
        """Generate project context and objective"""
        doc = "## 2. Project Context and Objective\n\n"

        doc += "### 2.1 Project Background\n\n"
        doc += f"{metadata.get('description', 'No description available.')}\n\n"

        doc += "### 2.2 Change Overview\n\n"
        if business_scope.get('future_state'):
            doc += f"{business_scope['future_state']}\n\n"
        else:
            doc += "This initiative introduces enhancements to the existing system.\n\n"

        doc += "---\n\n"
        return doc

    def _generate_business_objectives(self) -> str:
        """Generate business objectives section"""
        doc = "### 2.3 Business Objectives\n\n"
        doc += "| Objective ID | Description |\n"
        doc += "|--------------|-------------|\n"
        doc += "| BO-001 | Ensure compliance with regulatory requirements |\n"
        doc += "| BO-002 | Improve operational efficiency |\n"
        doc += "| BO-003 | Enhance customer experience |\n"
        doc += "\n---\n\n"
        return doc

    def _generate_assumptions_dependencies(self, assumptions_deps: Dict) -> str:
        """Generate assumptions and dependencies"""
        doc = "### 2.4 Assumptions and Dependencies\n\n"

        if assumptions_deps.get('assumptions'):
            doc += "**Assumptions:**\n\n"
            doc += "| Assumption | Description |\n"
            doc += "|------------|-------------|\n"
            for assumption in assumptions_deps['assumptions']:
                doc += f"| {assumption} | |\n"
            doc += "\n"

        if assumptions_deps.get('dependencies'):
            doc += "**Dependencies:**\n\n"
            doc += "| Dependency | Description |\n"
            doc += "|------------|-------------|\n"
            for dependency in assumptions_deps['dependencies']:
                doc += f"| {dependency} | |\n"
            doc += "\n"

        doc += "---\n\n"
        return doc

    def _generate_risks(self, risks: List[str]) -> str:
        """Generate risk & mitigation section"""
        doc = "### 2.5 Risk & Mitigation\n\n"

        if risks:
            for risk in risks:
                doc += f"- {risk}\n"
        else:
            doc += "None identified.\n"

        doc += "\n---\n\n"
        return doc

    def _generate_business_scope(self, business_scope: Dict) -> str:
        """Generate business scope & scenarios"""
        doc = "## 3. Business Scope & Scenarios\n\n"

        doc += "### 3.1 Current State (AS-IS)\n\n"
        doc += f"{business_scope.get('current_state', 'No current state documented.')}\n\n"

        doc += "### 3.2 Future State (TO-BE)\n\n"
        doc += f"{business_scope.get('future_state', 'No future state documented.')}\n\n"

        doc += "### 3.3 Within Scope\n\n"
        if business_scope.get('within_scope'):
            for item in business_scope['within_scope']:
                doc += f"- {item}\n"
        else:
            doc += "To be determined.\n"
        doc += "\n"

        doc += "### 3.4 Out of Scope\n\n"
        if business_scope.get('out_of_scope'):
            for item in business_scope['out_of_scope']:
                doc += f"- {item}\n"
        else:
            doc += "To be determined.\n"
        doc += "\n"

        doc += "---\n\n"
        return doc

    def _generate_requirements_catalogue(self, requirements: Dict, processed: List[Dict]) -> str:
        """Generate requirements catalogue overview"""
        doc = "## 4. Requirements Catalogue\n\n"
        doc += "### 4.1 Requirements Overview and Prioritization\n\n"

        doc += "| BRD-ID | Description | MoSCoW |\n"
        doc += "|--------|-------------|--------|\n"

        # Use processed requirements if available, otherwise use extracted
        req_list = processed if processed else requirements.get('functional', [])

        for idx, req in enumerate(req_list[:10], 1):  # Show first 10
            if isinstance(req, dict):
                req_id = req.get('id', f'REQ-{idx:03d}')
                description = req.get('user_story', req.get('text', 'N/A'))[:80]
                priority = req.get('priority', 'Must')
            else:
                req_id = f'REQ-{idx:03d}'
                description = str(req)[:80]
                priority = 'Must'

            doc += f"| {req_id} | {description}... | {priority} |\n"

        doc += "\n---\n\n"
        return doc

    def _generate_functional_requirements(self, requirements: Dict, processed: List[Dict]) -> str:
        """Generate functional requirements with user stories"""
        doc = "## 5. Functional Requirements\n\n"

        fr_list = requirements.get('functional', [])

        if not fr_list:
            fr_list = [r for r in (processed or []) if not r.get('is_nfr', False)]

        for idx, req in enumerate(fr_list, 1):
            if isinstance(req, dict) and req.get('id'):
                # User story format
                doc += f"### {req['id']}\n\n"

                if req.get('user_story'):
                    doc += "**User Story:**\n"
                    doc += f"> {req['user_story']}\n\n"

                if req.get('acceptance_criteria'):
                    doc += "**Acceptance Criteria:**\n"
                    for criterion in req['acceptance_criteria']:
                        if criterion.strip():
                            doc += f"- {criterion}\n"
                    doc += "\n"

                if req.get('priority'):
                    doc += f"**Priority:** {req['priority']}\n\n"

                # Add ML analysis if available
                if req.get('has_issues'):
                    doc += "**⚠️ Quality Issues Detected:**\n"
                    for issue in req.get('issues', []):
                        doc += f"- [{issue.get('severity', 'N/A').upper()}] {issue.get('message', 'N/A')}\n"
                    doc += "\n"

            else:
                # Simple requirement format
                doc += f"{idx}. **{req if isinstance(req, str) else req.get('text', 'N/A')}**\n\n"

        doc += "---\n\n"
        return doc

    def _generate_non_functional_requirements(self, requirements: Dict, processed: List[Dict]) -> str:
        """Generate non-functional requirements"""
        doc = "## 6. Non-Functional Requirements\n\n"

        nfr_list = requirements.get('non_functional', [])

        if not nfr_list and processed:
            nfr_list = [r for r in processed if r.get('is_nfr', False)]

        # Group by subtype
        nfr_by_type = defaultdict(list)
        for req in nfr_list:
            if isinstance(req, dict):
                subtype = req.get('subtype', 'Other')
                nfr_by_type[subtype].append(req)

        for nfr_type, reqs in nfr_by_type.items():
            doc += f"### {nfr_type} Requirements\n\n"
            for idx, req in enumerate(reqs, 1):
                req_text = req.get('text', req.get('user_story', 'N/A'))
                doc += f"{idx}. {req_text}\n"
            doc += "\n"

        if not nfr_by_type:
            doc += "None specified.\n\n"

        doc += "---\n\n"
        return doc

    def _generate_appendix(self) -> str:
        """Generate appendix"""
        doc = "## 7. Appendix\n\n"
        doc += "N/A\n\n"
        doc += "---\n\n"
        doc += f"*This document was automatically generated using AI-driven requirements analysis.*\n\n"
        doc += f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        return doc


if __name__ == "__main__":
    # Test enterprise BRD generation
    print("Testing Enterprise BRD Generator...")

    # Sample extracted data
    sample_data = {
        'metadata': {
            'project_name': 'Test Project',
            'version': '1.0',
            'author': 'Test Author',
            'issue_date': 'Nov 17, 2025',
            'tdf_id': 'TDF-10369',
            'description': 'Enhancement of Total Loss Notification Workflow'
        },
        'stakeholders': [
            {'role': 'Project Manager', 'name': 'John Doe', 'department': 'IT'},
            {'role': 'Business Analyst', 'name': 'Jane Smith', 'department': 'Business'}
        ],
        'glossary': [
            {'term': 'BRD', 'description': 'Business Requirements Document'},
            {'term': 'FR', 'description': 'Functional Requirement'}
        ],
        'business_scope': {
            'current_state': 'Manual process for handling total loss claims.',
            'future_state': 'Automated digital workflow with SMS notifications.',
            'within_scope': ['SMS notifications', 'Auto-approval', 'Email notifications'],
            'out_of_scope': ['Integration with external systems']
        },
        'requirements': {
            'functional': [
                {
                    'id': 'FR:01',
                    'user_story': 'As a system, I want to send SMS to customers',
                    'acceptance_criteria': ['SMS sent to registered number', 'URL valid for 5 days'],
                    'priority': 'Must'
                }
            ],
            'non_functional': []
        }
    }

    generator = EnterpriseBRDGenerator()
    brd = generator.generate_comprehensive_brd(sample_data)

    print("\n" + "=" * 80)
    print("GENERATED BRD PREVIEW (First 2000 chars)")
    print("=" * 80)
    print(brd[:2000])
    print("\n... (truncated)")
    print("\n✓ Enterprise BRD generation working!")
