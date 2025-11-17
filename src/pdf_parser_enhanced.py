"""
Enhanced PDF Parser Module - Extract structured BRD sections including tables
"""

import re
import pdfplumber
from typing import List, Dict, Tuple, Optional
from PyPDF2 import PdfReader


class EnhancedPDFExtractor:
    """Extract comprehensive BRD data from PDF including tables and structured sections"""

    def __init__(self):
        self.requirement_patterns = [
            r'^(\d+)\.\s+(.+)',
            r'((?:FR|NFR|TDF)[-\s]*\d+)\s*[:\.]\s*(.+)',
            r'^[-•*]\s+(.+)',
            r'(.+\bshall\b.+)',
            r'(.+\bmust\b.+)',
        ]

    def extract_complete_brd(self, pdf_path: str) -> Dict:
        """
        Extract all BRD sections including tables and structured data

        Returns:
            Comprehensive dictionary with all BRD sections
        """
        print(f"📄 Opening PDF: {pdf_path}")

        with pdfplumber.open(pdf_path) as pdf:
            # Extract text and tables from all pages
            full_text = ""
            all_tables = []

            for page_num, page in enumerate(pdf.pages, 1):
                print(f"  Processing page {page_num}/{len(pdf.pages)}...")

                # Extract text
                page_text = page.extract_text()
                if page_text:
                    full_text += f"\n\n=== PAGE {page_num} ===\n\n{page_text}"

                # Extract tables
                tables = page.extract_tables()
                if tables:
                    for table_idx, table in enumerate(tables):
                        all_tables.append({
                            'page': page_num,
                            'table_index': table_idx,
                            'data': table
                        })

        print(f"✓ Extracted {len(pdf.pages)} pages, {len(all_tables)} tables")

        # Parse different sections
        result = {
            'metadata': self._extract_metadata(full_text),
            'stakeholders': self._extract_stakeholders(all_tables, full_text),
            'glossary': self._extract_glossary(all_tables, full_text),
            'business_scope': self._extract_business_scope(full_text),
            'change_impact': self._extract_change_impact(full_text),
            'compliance': self._extract_compliance(full_text),
            'requirements': self._extract_requirements(full_text),
            'assumptions_dependencies': self._extract_assumptions_dependencies(full_text),
            'risks': self._extract_risks(full_text),
            'raw_text': full_text,
            'tables': all_tables
        }

        return result

    def _extract_metadata(self, text: str) -> Dict:
        """Extract document metadata"""
        metadata = {
            'project_name': '',
            'version': '',
            'author': '',
            'issue_date': '',
            'tdf_id': '',
            'description': ''
        }

        lines = text.split('\n')

        for line in lines[:100]:
            line = line.strip()

            # TDF ID
            tdf_match = re.search(r'TDF[-\s]*(\d+)', line, re.IGNORECASE)
            if tdf_match and not metadata['tdf_id']:
                metadata['tdf_id'] = f"TDF-{tdf_match.group(1)}"

            # Project/Demand Name
            if re.search(r'(?:project|demand)\s*name\s*[:：]', line, re.IGNORECASE):
                metadata['project_name'] = re.sub(
                    r'(?:project|demand)\s*name\s*[:：]\s*', '', line, flags=re.IGNORECASE
                ).strip()

            # Version
            if re.search(r'version\s*(?:no|number)?\s*[:：]', line, re.IGNORECASE):
                metadata['version'] = re.sub(
                    r'version\s*(?:no|number)?\s*[:：]\s*', '', line, flags=re.IGNORECASE
                ).strip()

            # Author
            if re.search(r'author\s*(?:name)?\s*[:：]', line, re.IGNORECASE):
                metadata['author'] = re.sub(
                    r'author\s*(?:name)?\s*[:：]\s*', '', line, flags=re.IGNORECASE
                ).strip()

            # Issue Date
            if re.search(r'issue\s*date\s*[:：]', line, re.IGNORECASE):
                metadata['issue_date'] = re.sub(
                    r'issue\s*date\s*[:：]\s*', '', line, flags=re.IGNORECASE
                ).strip()

        # Extract description from Business Requirements Document title area
        desc_match = re.search(
            r'Business Requirements Document\s+([^\n]+(?:\n[^\n]+)?)',
            text,
            re.IGNORECASE
        )
        if desc_match:
            metadata['description'] = desc_match.group(1).strip()

        return metadata

    def _extract_stakeholders(self, tables: List[Dict], text: str) -> List[Dict]:
        """Extract stakeholders from table"""
        stakeholders = []

        # Look for stakeholders table
        for table_info in tables:
            table = table_info['data']
            if not table or len(table) < 2:
                continue

            # Check if this is the stakeholders table
            header = [str(cell).lower() if cell else '' for cell in table[0]]

            if any('role' in h or 'business name' in h for h in header):
                # Found stakeholders table
                for row in table[1:]:
                    if row and len(row) >= 2:
                        role = str(row[0]).strip() if row[0] else ''
                        name = str(row[1]).strip() if row[1] else ''
                        department = str(row[2]).strip() if len(row) > 2 and row[2] else ''

                        if role and name:
                            stakeholders.append({
                                'role': role,
                                'name': name,
                                'department': department
                            })

        return stakeholders

    def _extract_glossary(self, tables: List[Dict], text: str) -> List[Dict]:
        """Extract glossary of terms"""
        glossary = []

        # Look for glossary table
        for table_info in tables:
            table = table_info['data']
            if not table or len(table) < 2:
                continue

            # Check if this is the glossary table
            header = [str(cell).lower() if cell else '' for cell in table[0]]

            if 'terminology' in ' '.join(header) or 'description' in ' '.join(header):
                # Found glossary table
                for row in table[1:]:
                    if row and len(row) >= 2:
                        term = str(row[0]).strip() if row[0] else ''
                        description = str(row[1]).strip() if row[1] else ''

                        if term and description and len(term) < 50:
                            glossary.append({
                                'term': term,
                                'description': description
                            })

        return glossary

    def _extract_business_scope(self, text: str) -> Dict:
        """Extract business scope sections"""
        scope = {
            'current_state': '',
            'future_state': '',
            'within_scope': [],
            'out_of_scope': []
        }

        # Extract Current State (AS-IS)
        as_is_match = re.search(
            r'Current State\s*\(AS-IS\)\s*\n+(.+?)(?=\n\n(?:Future State|Within Scope|Out of Scope|\d+\.))',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if as_is_match:
            scope['current_state'] = as_is_match.group(1).strip()

        # Extract Future State (TO-BE)
        to_be_match = re.search(
            r'Future State\s*\(TO-BE\)\s*\n+(.+?)(?=\n\n(?:Within Scope|Out of Scope|\d+\.))',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if to_be_match:
            scope['future_state'] = to_be_match.group(1).strip()

        # Extract Within Scope
        within_match = re.search(
            r'Within Scope\s*\n+(.+?)(?=\n\n(?:Out of Scope|\d+\.))',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if within_match:
            within_text = within_match.group(1)
            scope['within_scope'] = [
                line.strip().lstrip('1234567890.-')
                for line in within_text.split('\n')
                if line.strip() and not line.strip().startswith('===')
            ]

        # Extract Out of Scope
        out_match = re.search(
            r'Out of Scope\s*\n+(.+?)(?=\n\n\d+\.)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if out_match:
            out_text = out_match.group(1)
            scope['out_of_scope'] = [
                line.strip().lstrip('1234567890.-')
                for line in out_text.split('\n')
                if line.strip() and not line.strip().startswith('===')
            ]

        return scope

    def _extract_change_impact(self, text: str) -> Dict:
        """Extract change impact analysis sections"""
        impact = {
            'business_areas': '',
            'classification': '',
            'compliance': {},
            'impacted_channels': []
        }

        # Extract business areas
        ba_match = re.search(
            r'Business Area:\s*(.+)',
            text,
            re.IGNORECASE
        )
        if ba_match:
            impact['business_areas'] = ba_match.group(1).strip()

        # Extract change classification
        class_match = re.search(
            r'Change Classification[:\s]+(.+?)(?:Change|$)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if class_match:
            impact['classification'] = class_match.group(1).strip()

        # Extract impacted channels
        channels = []
        if re.search(r'☑\s*Website', text):
            channels.append('Website')
        if re.search(r'☑\s*Apigee', text):
            channels.append('Apigee')
        if re.search(r'☑\s*Neutrinos', text):
            channels.append('Neutrinos')
        if re.search(r'☑\s*NaaS', text):
            channels.append('NaaS')

        impact['impacted_channels'] = channels

        return impact

    def _extract_compliance(self, text: str) -> Dict:
        """Extract compliance and regulatory information"""
        compliance = {
            'ia_compliant': False,
            'requires_reporting': False,
            'legal_risks': False
        }

        # Check IA compliance
        if re.search(r'Insurance Authority.*?☑\s*Yes', text, re.IGNORECASE | re.DOTALL):
            compliance['ia_compliant'] = True

        return compliance

    def _extract_requirements(self, text: str) -> Dict:
        """Extract requirements organized by type"""
        requirements = {
            'functional': [],
            'non_functional': [],
            'all': []
        }

        # Find Functional Requirements section
        fr_section = self._extract_section_text(
            text,
            r'Functional Requirements',
            r'Non-Functional Requirements'
        )

        if fr_section:
            fr_list = self._parse_user_stories(fr_section)
            requirements['functional'] = fr_list

        # Find Non-Functional Requirements section
        nfr_section = self._extract_section_text(
            text,
            r'Non-Functional Requirements',
            r'(?:Appendix|Questions)'
        )

        if nfr_section:
            nfr_list = self._parse_requirements_from_text(nfr_section)
            requirements['non_functional'] = nfr_list

        requirements['all'] = requirements['functional'] + requirements['non_functional']

        return requirements

    def _parse_user_stories(self, text: str) -> List[Dict]:
        """Parse user stories in FR:XX format"""
        stories = []

        # Pattern for FR:XX Story ID
        story_pattern = r'(FR:\s*\d+)\s+(.+?)(?=FR:\s*\d+|$)'
        matches = re.finditer(story_pattern, text, re.IGNORECASE | re.DOTALL)

        for match in matches:
            story_id = match.group(1).strip()
            story_content = match.group(2).strip()

            # Extract user story
            user_story_match = re.search(
                r'User Story\s+(.+?)(?=Acceptance|Business rules|Priority|$)',
                story_content,
                re.IGNORECASE | re.DOTALL
            )
            user_story = user_story_match.group(1).strip() if user_story_match else ''

            # Extract acceptance criteria
            acceptance = []
            ac_match = re.search(
                r'Acceptance\s*Criteria\s*(.+?)(?=Business rules|Priority|Comments|$)',
                story_content,
                re.IGNORECASE | re.DOTALL
            )
            if ac_match:
                ac_text = ac_match.group(1)
                acceptance = [
                    line.strip().lstrip('1234567890.-')
                    for line in ac_text.split('\n')
                    if line.strip() and re.search(r'\w+', line)
                ]

            # Extract priority
            priority_match = re.search(r'Priority\s*(.+?)(?=Comments|$)', story_content, re.IGNORECASE)
            priority = priority_match.group(1).strip() if priority_match else ''

            stories.append({
                'id': story_id,
                'user_story': user_story,
                'acceptance_criteria': acceptance,
                'priority': priority
            })

        return stories

    def _parse_requirements_from_text(self, text: str) -> List[str]:
        """Parse plain text requirements"""
        requirements = []
        lines = text.split('\n')

        for line in lines:
            line = line.strip()
            if not line or len(line) < 15:
                continue

            for pattern in self.requirement_patterns:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    req_text = match.groups()[-1].strip()
                    if self._is_valid_requirement(req_text):
                        requirements.append(req_text)
                    break

        return requirements

    def _extract_assumptions_dependencies(self, text: str) -> Dict:
        """Extract assumptions and dependencies"""
        result = {
            'assumptions': [],
            'dependencies': []
        }

        # Find assumptions section
        assumptions_section = self._extract_section_text(
            text,
            r'Assumptions and Dependencies',
            r'Risk'
        )

        if assumptions_section:
            lines = assumptions_section.split('\n')
            for line in lines:
                line = line.strip()
                if 'TDF-' in line and 'AS-' in line:
                    result['assumptions'].append(line)
                elif 'TDF-' in line and 'DE-' in line:
                    result['dependencies'].append(line)

        return result

    def _extract_risks(self, text: str) -> List[str]:
        """Extract risks and mitigation"""
        risks = []

        risk_section = self._extract_section_text(
            text,
            r'Risk & Mitigation',
            r'\d+\.\s+Business Scope'
        )

        if risk_section and 'None' not in risk_section:
            lines = risk_section.split('\n')
            for line in lines:
                line = line.strip()
                if line and len(line) > 10:
                    risks.append(line)

        return risks

    def _extract_section_text(self, text: str, start_pattern: str, end_pattern: str) -> str:
        """Extract text between two section markers"""
        pattern = f'{start_pattern}(.+?)(?={end_pattern})'
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)

        if match:
            return match.group(1).strip()
        return ""

    def _is_valid_requirement(self, text: str) -> bool:
        """Check if text is a valid requirement"""
        if len(text) < 15:
            return False

        verb_patterns = [
            r'\bshall\b', r'\bmust\b', r'\bwill\b', r'\bshould\b',
            r'\bcan\b', r'\bmay\b', r'\bneed\b', r'\brequire\b'
        ]

        has_verb = any(re.search(pattern, text, re.IGNORECASE) for pattern in verb_patterns)
        if not has_verb:
            return False

        if text.strip().endswith('?'):
            return False

        if text.isupper() and len(text) > 20:
            return False

        return True


if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) < 2:
        print("Usage: python pdf_parser_enhanced.py <path_to_pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]

    print("=" * 80)
    print("ENHANCED PDF EXTRACTOR - TEST")
    print("=" * 80)
    print()

    extractor = EnhancedPDFExtractor()
    result = extractor.extract_complete_brd(pdf_path)

    print("\n" + "=" * 80)
    print("EXTRACTION RESULTS")
    print("=" * 80)

    print("\n📋 METADATA:")
    print("-" * 80)
    for key, value in result['metadata'].items():
        print(f"  {key}: {value}")

    print("\n👥 STAKEHOLDERS:")
    print("-" * 80)
    for sh in result['stakeholders']:
        print(f"  • {sh['name']} - {sh['role']} ({sh['department']})")

    print(f"\n📖 GLOSSARY: {len(result['glossary'])} terms")
    print("-" * 80)
    for term in result['glossary'][:5]:
        print(f"  • {term['term']}: {term['description'][:60]}...")

    print("\n🎯 BUSINESS SCOPE:")
    print("-" * 80)
    print(f"  Current State: {result['business_scope']['current_state'][:100]}...")
    print(f"  Future State: {result['business_scope']['future_state'][:100]}...")
    print(f"  Within Scope: {len(result['business_scope']['within_scope'])} items")
    print(f"  Out of Scope: {len(result['business_scope']['out_of_scope'])} items")

    print("\n📝 REQUIREMENTS:")
    print("-" * 80)
    print(f"  Functional: {len(result['requirements']['functional'])}")
    print(f"  Non-Functional: {len(result['requirements']['non_functional'])}")
    print(f"  Total: {len(result['requirements']['all'])}")

    if result['requirements']['functional']:
        print("\n  Sample Functional Requirement:")
        fr = result['requirements']['functional'][0]
        print(f"    ID: {fr.get('id', 'N/A')}")
        print(f"    Story: {fr.get('user_story', 'N/A')[:80]}...")

    print("\n✓ Extraction completed!")
