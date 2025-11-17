"""
PDF Parser Module - Extract requirements from PDF BRD documents
"""

import re
import pdfplumber
from typing import List, Dict, Tuple
from PyPDF2 import PdfReader


class PDFRequirementExtractor:
    """Extract requirements from BRD PDF files"""

    def __init__(self):
        self.requirement_patterns = [
            # Pattern for numbered requirements: "1. The system shall..."
            r'^(\d+)\.\s+(.+)',
            # Pattern for FR/NFR IDs: "FR01:", "NFR-001:", "TDF-10369 FR01"
            r'((?:FR|NFR|TDF)[-\s]*\d+)\s*[:\.]\s*(.+)',
            # Pattern for bullet points: "- The system shall..."
            r'^[-•*]\s+(.+)',
            # Pattern for "shall" statements
            r'(.+\bshall\b.+)',
            # Pattern for "must" statements
            r'(.+\bmust\b.+)',
        ]

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract all text from PDF file

        Args:
            pdf_path: Path to PDF file

        Returns:
            Extracted text content
        """
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

    def extract_requirements_from_text(self, text: str) -> List[str]:
        """
        Extract individual requirements from text

        Args:
            text: Text content to parse

        Returns:
            List of requirement strings
        """
        requirements = []
        lines = text.split('\n')

        for line in lines:
            line = line.strip()

            # Skip empty lines and very short lines
            if not line or len(line) < 10:
                continue

            # Skip common header/footer patterns
            if self._is_header_or_footer(line):
                continue

            # Check if line matches any requirement pattern
            for pattern in self.requirement_patterns:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    # Extract the requirement text (last group)
                    req_text = match.groups()[-1].strip()

                    # Clean up the requirement text
                    req_text = self._clean_requirement(req_text)

                    # Only add if it looks like a valid requirement
                    if self._is_valid_requirement(req_text):
                        requirements.append(req_text)
                    break

        # Remove duplicates while preserving order
        return list(dict.fromkeys(requirements))

    def extract_requirements_from_sections(self, text: str) -> Dict[str, List[str]]:
        """
        Extract requirements organized by sections (FR, NFR, etc.)

        Args:
            text: Text content to parse

        Returns:
            Dictionary with section names as keys and lists of requirements as values
        """
        sections = {
            'functional': [],
            'non_functional': [],
            'other': []
        }

        # Split text into sections
        fr_section = self._extract_section(text,
            r'(?:Functional Requirements|FR\s*:)',
            r'(?:Non-Functional Requirements|NFR\s*:|Non Functional)')

        nfr_section = self._extract_section(text,
            r'(?:Non-Functional Requirements|NFR\s*:|Non Functional)',
            r'(?:Appendix|Questions|Next Steps|$)')

        if fr_section:
            sections['functional'] = self.extract_requirements_from_text(fr_section)

        if nfr_section:
            sections['non_functional'] = self.extract_requirements_from_text(nfr_section)

        # If no clear sections, extract all
        if not sections['functional'] and not sections['non_functional']:
            all_reqs = self.extract_requirements_from_text(text)
            sections['other'] = all_reqs

        return sections

    def extract_metadata_from_pdf(self, text: str) -> Dict[str, str]:
        """
        Extract metadata from BRD (project name, version, etc.)

        Args:
            text: Text content to parse

        Returns:
            Dictionary with metadata
        """
        metadata = {
            'project_name': '',
            'version': '',
            'author': '',
            'date': '',
            'stakeholders': []
        }

        lines = text.split('\n')

        for line in lines[:50]:  # Check first 50 lines for metadata
            line = line.strip()

            # Extract project name
            if re.search(r'project\s*name\s*[:：]', line, re.IGNORECASE):
                metadata['project_name'] = re.sub(r'project\s*name\s*[:：]\s*', '', line, flags=re.IGNORECASE).strip()

            # Extract version
            if re.search(r'version\s*(?:no|number)?\s*[:：]', line, re.IGNORECASE):
                metadata['version'] = re.sub(r'version\s*(?:no|number)?\s*[:：]\s*', '', line, flags=re.IGNORECASE).strip()

            # Extract author
            if re.search(r'author\s*(?:name)?\s*[:：]', line, re.IGNORECASE):
                metadata['author'] = re.sub(r'author\s*(?:name)?\s*[:：]\s*', '', line, flags=re.IGNORECASE).strip()

            # Extract date
            if re.search(r'(?:issue\s*)?date\s*[:：]', line, re.IGNORECASE):
                metadata['date'] = re.sub(r'(?:issue\s*)?date\s*[:：]\s*', '', line, flags=re.IGNORECASE).strip()

            # Extract stakeholders
            if re.search(r'stakeholders?\s*[:：]', line, re.IGNORECASE):
                stakeholder_text = re.sub(r'stakeholders?\s*[:：]\s*', '', line, flags=re.IGNORECASE).strip()
                metadata['stakeholders'] = [s.strip() for s in stakeholder_text.split(',')]

        return metadata

    def extract_from_pdf(self, pdf_path: str) -> Dict:
        """
        Complete extraction from PDF file

        Args:
            pdf_path: Path to PDF file

        Returns:
            Dictionary with requirements, metadata, and sections
        """
        # Extract text
        text = self.extract_text_from_pdf(pdf_path)

        # Extract metadata
        metadata = self.extract_metadata_from_pdf(text)

        # Extract requirements by section
        sections = self.extract_requirements_from_sections(text)

        # Get all requirements
        all_requirements = (
            sections['functional'] +
            sections['non_functional'] +
            sections['other']
        )

        return {
            'metadata': metadata,
            'sections': sections,
            'all_requirements': all_requirements,
            'total_count': len(all_requirements)
        }

    def _extract_section(self, text: str, start_pattern: str, end_pattern: str) -> str:
        """Extract text between two patterns"""
        start_match = re.search(start_pattern, text, re.IGNORECASE)
        if not start_match:
            return ""

        start_pos = start_match.end()
        end_match = re.search(end_pattern, text[start_pos:], re.IGNORECASE)

        if end_match:
            return text[start_pos:start_pos + end_match.start()]
        else:
            return text[start_pos:]

    def _is_header_or_footer(self, line: str) -> bool:
        """Check if line is a header or footer"""
        header_footer_patterns = [
            r'^\d+\s*\|\s*P\s*a\s*g\s*e',  # "1 | P a g e"
            r'All rights reserved',
            r'Classified as',
            r'Confidential',
            r'^Page\s+\d+',
            r'^\d+\s*/\s*\d+$',  # "1/10"
        ]

        for pattern in header_footer_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                return True

        return False

    def _clean_requirement(self, text: str) -> str:
        """Clean up requirement text"""
        # Remove leading/trailing whitespace
        text = text.strip()

        # Remove trailing periods if present
        text = text.rstrip('.')

        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        return text

    def _is_valid_requirement(self, text: str) -> bool:
        """
        Check if text is a valid requirement

        Args:
            text: Requirement text to validate

        Returns:
            True if valid requirement
        """
        # Must have minimum length
        if len(text) < 15:
            return False

        # Must contain at least one verb
        verb_patterns = [
            r'\bshall\b', r'\bmust\b', r'\bwill\b', r'\bshould\b',
            r'\bcan\b', r'\bmay\b', r'\bneed\b', r'\brequire\b'
        ]

        has_verb = any(re.search(pattern, text, re.IGNORECASE) for pattern in verb_patterns)
        if not has_verb:
            return False

        # Should not be a question
        if text.strip().endswith('?'):
            return False

        # Should not be all uppercase (likely a heading)
        if text.isupper() and len(text) > 20:
            return False

        return True


def extract_requirements_from_pdf_file(pdf_path: str) -> Tuple[List[str], Dict]:
    """
    Convenience function to extract requirements from PDF

    Args:
        pdf_path: Path to PDF file

    Returns:
        Tuple of (requirements list, metadata dict)
    """
    extractor = PDFRequirementExtractor()
    result = extractor.extract_from_pdf(pdf_path)

    return result['all_requirements'], result['metadata']


if __name__ == "__main__":
    # Test the PDF extractor
    import sys

    if len(sys.argv) < 2:
        print("Usage: python pdf_parser.py <path_to_pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]

    print("=" * 80)
    print("PDF REQUIREMENT EXTRACTOR - TEST")
    print("=" * 80)
    print(f"\nPDF File: {pdf_path}\n")

    try:
        extractor = PDFRequirementExtractor()
        result = extractor.extract_from_pdf(pdf_path)

        print("METADATA")
        print("-" * 80)
        for key, value in result['metadata'].items():
            print(f"{key}: {value}")

        print("\n\nREQUIREMENTS BY SECTION")
        print("-" * 80)
        for section, reqs in result['sections'].items():
            if reqs:
                print(f"\n{section.upper()} ({len(reqs)} requirements):")
                for i, req in enumerate(reqs[:5], 1):  # Show first 5
                    print(f"  {i}. {req[:100]}...")

        print("\n\nSUMMARY")
        print("-" * 80)
        print(f"Total Requirements Extracted: {result['total_count']}")
        print(f"Functional: {len(result['sections']['functional'])}")
        print(f"Non-Functional: {len(result['sections']['non_functional'])}")
        print(f"Other: {len(result['sections']['other'])}")

        print("\n✓ Extraction completed successfully!")

    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
