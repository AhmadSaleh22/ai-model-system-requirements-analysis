"""
Business Requirements Document (BRD) Generator
"""

from datetime import datetime
from typing import List, Dict
from collections import defaultdict
from . import config


class BRDGenerator:
    """Generate professional Business Requirements Documents"""

    def __init__(self):
        self.version = config.BRD_VERSION

    def _format_requirement_list(self, requirements: List[Dict], numbered=True) -> str:
        """Format list of requirements"""
        if not requirements:
            return "*No requirements in this category.*\n"

        output = ""
        for i, req in enumerate(requirements, 1):
            if numbered:
                prefix = f"{i}. "
            else:
                prefix = "- "

            req_text = req.get('text', req.get('requirement', ''))

            # Add ambiguity indicators
            if req.get('has_ambiguity', False):
                prefix += "⚠️ "

            output += f"{prefix}**{req_text}**\n"

            # Add classification info if available
            if req.get('subtype'):
                output += f"   *Type: {req['subtype']}*\n"

            # Add ambiguity issues
            if req.get('issues'):
                output += f"   *Issues detected: {len(req['issues'])}*\n"

            output += "\n"

        return output

    def _format_nfr_section(self, nfr_by_type: Dict) -> str:
        """Format Non-Functional Requirements section"""
        output = ""

        # Order NFR types by importance
        priority_order = [
            'Security', 'Performance', 'Usability', 'Reliability',
            'Maintainability', 'Scalability', 'Availability',
            'Operability', 'Portability', 'Legal', 'Fault-tolerance'
        ]

        for nfr_type in priority_order:
            if nfr_type in nfr_by_type:
                reqs = nfr_by_type[nfr_type]
                output += f"### {nfr_type} Requirements\n\n"
                output += self._format_requirement_list(reqs)
                output += "\n"

        # Add any other NFR types not in priority order
        for nfr_type, reqs in nfr_by_type.items():
            if nfr_type not in priority_order:
                output += f"### {nfr_type} Requirements\n\n"
                output += self._format_requirement_list(reqs)
                output += "\n"

        return output if output else "*No non-functional requirements specified.*\n"

    def _format_ambiguity_section(self, ambiguous_reqs: List[Dict]) -> str:
        """Format ambiguity section"""
        if not ambiguous_reqs:
            return "*All requirements are clear and unambiguous.* ✓\n"

        output = ""
        for i, req in enumerate(ambiguous_reqs, 1):
            req_text = req.get('text', req.get('requirement', ''))
            issues = req.get('issues', [])

            output += f"{i}. **{req_text}**\n"
            output += f"   - Quality: {req.get('quality', 'Unknown')}\n"
            output += f"   - Ambiguity Score: {req.get('ambiguity_score', 0)}/10\n"
            output += f"   - Issues Detected:\n"

            for issue in issues:
                output += f"     - [{issue['severity'].upper()}] {issue['message']}\n"
                output += f"       *{issue['suggestion']}*\n"

            output += "\n"

        return output

    def _generate_questions(self, ambiguous_reqs: List[Dict]) -> List[str]:
        """Generate clarification questions"""
        questions = []

        for req in ambiguous_reqs:
            issues = req.get('issues', [])
            for issue in issues:
                if 'question' in issue:
                    questions.append(issue['question'])

        # Remove duplicates while preserving order
        seen = set()
        unique_questions = []
        for q in questions:
            if q not in seen:
                seen.add(q)
                unique_questions.append(q)

        return unique_questions

    def _format_questions(self, questions: List[str]) -> str:
        """Format questions section"""
        if not questions:
            return "*No clarification questions at this time.* ✓\n"

        output = ""
        for i, question in enumerate(questions, 1):
            output += f"{i}. {question}\n"

        return output

    def _calculate_statistics(self, requirements: List[Dict]) -> Dict:
        """Calculate statistics about requirements"""
        stats = {
            'total': len(requirements),
            'functional': 0,
            'non_functional': 0,
            'ambiguous': 0,
            'clear': 0,
            'by_type': defaultdict(int)
        }

        for req in requirements:
            if req.get('is_nfr', False) or req.get('type') == 'Non-Functional':
                stats['non_functional'] += 1
                subtype = req.get('subtype', 'Other')
                stats['by_type'][subtype] += 1
            else:
                stats['functional'] += 1

            if req.get('has_ambiguity', False):
                stats['ambiguous'] += 1
            else:
                stats['clear'] += 1

        return stats

    def generate(
        self,
        requirements: List[Dict],
        project_name: str = "Untitled Project",
        project_description: str = "",
        stakeholders: List[str] = None,
        include_statistics: bool = True
    ) -> str:
        """
        Generate a complete BRD document

        Args:
            requirements: List of requirement dictionaries with:
                - text/requirement: The requirement text
                - type/is_nfr: FR or NFR
                - subtype: NFR subtype (if applicable)
                - issues: List of ambiguity issues
                - has_ambiguity: Boolean
                - quality: Quality assessment
                - ambiguity_score: Score 0-10
            project_name: Name of the project
            project_description: Optional project description
            stakeholders: List of stakeholder names
            include_statistics: Whether to include statistics summary

        Returns:
            Markdown-formatted BRD document
        """
        # Group requirements
        functional_reqs = []
        nfr_by_type = defaultdict(list)
        ambiguous_reqs = []

        for req in requirements:
            # Determine if NFR
            is_nfr = req.get('is_nfr', False) or req.get('type') == 'Non-Functional'

            if is_nfr:
                subtype = req.get('subtype', 'Other')
                nfr_by_type[subtype].append(req)
            else:
                functional_reqs.append(req)

            # Track ambiguous requirements
            if req.get('has_ambiguity', False) or req.get('issues'):
                ambiguous_reqs.append(req)

        # Calculate statistics
        stats = self._calculate_statistics(requirements)

        # Generate questions
        questions = self._generate_questions(ambiguous_reqs)

        # Build document
        doc = f"""# Business Requirements Document

## Project Information

**Project Name:** {project_name}

**Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}

**Version:** {self.version}

"""

        if project_description:
            doc += f"**Description:** {project_description}\n\n"

        if stakeholders:
            doc += f"**Stakeholders:** {', '.join(stakeholders)}\n\n"

        doc += "---\n\n"

        # Statistics Section
        if include_statistics:
            doc += f"""## Document Summary

| Metric | Count |
|--------|-------|
| Total Requirements | {stats['total']} |
| Functional Requirements | {stats['functional']} |
| Non-Functional Requirements | {stats['non_functional']} |
| Clear Requirements | {stats['clear']} ✓ |
| Requirements Needing Clarification | {stats['ambiguous']} ⚠️ |

"""

            if stats['by_type']:
                doc += "**NFR Breakdown:**\n\n"
                for nfr_type, count in sorted(stats['by_type'].items()):
                    doc += f"- {nfr_type}: {count}\n"
                doc += "\n"

            doc += "---\n\n"

        # Functional Requirements Section
        doc += f"""## 1. Functional Requirements

Functional requirements define *what* the system should do - specific behaviors, features, and functions.

{self._format_requirement_list(functional_reqs)}

---

"""

        # Non-Functional Requirements Section
        doc += f"""## 2. Non-Functional Requirements

Non-functional requirements define *how* the system should perform - quality attributes and constraints.

{self._format_nfr_section(nfr_by_type)}

---

"""

        # Ambiguity Section
        doc += f"""## 3. Requirements Needing Clarification

The following requirements contain ambiguities or lack specificity:

{self._format_ambiguity_section(ambiguous_reqs)}

---

"""

        # Questions Section
        doc += f"""## 4. Questions for Stakeholders

{self._format_questions(questions)}

---

"""

        # Footer
        doc += f"""## 5. Next Steps

1. Review all requirements with stakeholders
2. Address all clarification questions in Section 4
3. Refine ambiguous requirements identified in Section 3
4. Obtain stakeholder sign-off on finalized requirements
5. Proceed to design and development phase

---

*This document was automatically generated using AI-driven requirements analysis.*
*Document Version: {self.version}*
*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

"""

        return doc

    def save_to_file(self, document: str, filename: str = None):
        """Save BRD to markdown file"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"BRD_{timestamp}.md"

        filepath = f"{config.OUTPUT_DIR}/{filename}"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(document)

        print(f"✓ BRD saved to: {filepath}")
        return filepath


if __name__ == "__main__":
    # Test BRD generation
    print("Testing BRDGenerator...\n")

    generator = BRDGenerator()

    # Sample requirements
    test_requirements = [
        {
            'text': 'The system shall authenticate users via username and password.',
            'type': 'Functional',
            'is_nfr': False,
            'has_ambiguity': False,
            'issues': []
        },
        {
            'text': 'User data must be encrypted using AES-256.',
            'type': 'Non-Functional',
            'is_nfr': True,
            'subtype': 'Security',
            'has_ambiguity': False,
            'issues': []
        },
        {
            'text': 'The application should respond quickly to user actions.',
            'type': 'Non-Functional',
            'is_nfr': True,
            'subtype': 'Performance',
            'has_ambiguity': True,
            'quality': 'Poor',
            'ambiguity_score': 8,
            'issues': [
                {
                    'type': 'vague_term',
                    'severity': 'high',
                    'term': 'quickly',
                    'message': "Vague term 'quickly' found",
                    'suggestion': "Replace 'quickly' with specific response time",
                    'question': "What is the specific response time requirement?"
                }
            ]
        }
    ]

    # Generate BRD
    brd = generator.generate(
        test_requirements,
        project_name="Test E-Commerce System",
        project_description="A web-based e-commerce platform",
        stakeholders=["Product Manager", "Development Team", "QA Team"]
    )

    print(brd)
    print("\n✓ BRD generation module working correctly!")
