"""
Word Exporter - Convert BRD Markdown to Microsoft Word (.docx)
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
import re
from datetime import datetime
import os


class WordExporter:
    """Export BRD documents to Word format"""

    def __init__(self):
        pass

    def markdown_to_word(self, markdown_content: str, output_path: str, metadata: dict = None) -> str:
        """
        Convert Markdown BRD to Word document

        Args:
            markdown_content: Markdown text of the BRD
            output_path: Path where Word document should be saved
            metadata: Optional metadata (project name, author, etc.)

        Returns:
            Path to the generated Word file
        """

        # Create new document
        doc = Document()

        # Set up styles
        self._setup_styles(doc)

        # Add cover page if metadata provided
        if metadata:
            self._add_cover_page(doc, metadata)
            doc.add_page_break()

        # Parse and convert markdown to Word
        self._parse_markdown_to_word(doc, markdown_content)

        # Save document
        doc.save(output_path)

        return output_path

    def _setup_styles(self, doc):
        """Set up custom styles for the document"""

        # Modify existing styles
        styles = doc.styles

        # Heading 1
        h1_style = styles['Heading 1']
        h1_font = h1_style.font
        h1_font.name = 'Arial'
        h1_font.size = Pt(24)
        h1_font.color.rgb = RGBColor(26, 84, 144)  # Blue

        # Heading 2
        h2_style = styles['Heading 2']
        h2_font = h2_style.font
        h2_font.name = 'Arial'
        h2_font.size = Pt(18)
        h2_font.color.rgb = RGBColor(26, 84, 144)

        # Heading 3
        h3_style = styles['Heading 3']
        h3_font = h3_style.font
        h3_font.name = 'Arial'
        h3_font.size = Pt(14)
        h3_font.color.rgb = RGBColor(44, 90, 160)

        # Normal text
        normal_style = styles['Normal']
        normal_font = normal_style.font
        normal_font.name = 'Arial'
        normal_font.size = Pt(11)

    def _add_cover_page(self, doc, metadata):
        """Add professional cover page"""

        project_name = metadata.get('project_name', 'Business Requirements Document')
        tdf_id = metadata.get('tdf_id', '')
        version = metadata.get('version', '1.0')
        author = metadata.get('author', 'N/A')
        date = metadata.get('date', datetime.now().strftime('%B %d, %Y'))
        description = metadata.get('description', '')

        # Title
        title = doc.add_paragraph()
        title_run = title.add_run('Business Requirements Document')
        title_run.font.size = Pt(28)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(26, 84, 144)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        title.space_after = Pt(12)

        # Project name
        project = doc.add_paragraph()
        project_run = project.add_run(project_name)
        project_run.font.size = Pt(20)
        project_run.font.color.rgb = RGBColor(100, 100, 100)
        project.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        project.space_after = Pt(8)

        # TDF ID
        if tdf_id:
            tdf = doc.add_paragraph()
            tdf_run = tdf.add_run(tdf_id)
            tdf_run.font.size = Pt(14)
            tdf_run.font.color.rgb = RGBColor(100, 100, 100)
            tdf.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            tdf.space_after = Pt(20)

        # Description
        if description:
            desc = doc.add_paragraph()
            desc_run = desc.add_run(description)
            desc_run.font.size = Pt(12)
            desc_run.font.italic = True
            desc.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            desc.space_after = Pt(30)

        # Add some vertical space
        for _ in range(5):
            doc.add_paragraph()

        # Metadata table
        metadata_table = doc.add_table(rows=4, cols=2)
        metadata_table.style = 'Light Grid Accent 1'

        cells = metadata_table.rows[0].cells
        cells[0].text = 'Version:'
        cells[1].text = version

        cells = metadata_table.rows[1].cells
        cells[0].text = 'Author:'
        cells[1].text = author

        cells = metadata_table.rows[2].cells
        cells[0].text = 'Date:'
        cells[1].text = date

        cells = metadata_table.rows[3].cells
        cells[0].text = 'Generated:'
        cells[1].text = datetime.now().strftime('%B %d, %Y at %H:%M')

        # Style the table
        for row in metadata_table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    def _parse_markdown_to_word(self, doc, markdown_content):
        """Parse markdown content and add to Word document"""

        lines = markdown_content.split('\n')
        in_table = False
        in_code_block = False
        code_lines = []
        table_rows = []

        i = 0
        while i < len(lines):
            line = lines[i]

            # Code block
            if line.strip().startswith('```'):
                if in_code_block:
                    # End of code block
                    code_text = '\n'.join(code_lines)
                    code_para = doc.add_paragraph(code_text)
                    code_para.style = 'Intense Quote'
                    code_lines = []
                    in_code_block = False
                else:
                    # Start of code block
                    in_code_block = True
                i += 1
                continue

            if in_code_block:
                code_lines.append(line)
                i += 1
                continue

            # Heading 1
            if line.startswith('# '):
                text = line[2:].strip()
                doc.add_heading(text, level=1)

            # Heading 2
            elif line.startswith('## '):
                text = line[3:].strip()
                doc.add_heading(text, level=2)

            # Heading 3
            elif line.startswith('### '):
                text = line[4:].strip()
                doc.add_heading(text, level=3)

            # Table detection
            elif '|' in line and line.strip().startswith('|'):
                if not in_table:
                    in_table = True
                    table_rows = []

                # Clean up table row
                row_data = [cell.strip() for cell in line.split('|')[1:-1]]

                # Skip separator row (|---|---|)
                if all(re.match(r'^-+$', cell.strip()) for cell in row_data if cell.strip()):
                    i += 1
                    continue

                table_rows.append(row_data)

                # Check if next line is still part of table
                if i + 1 >= len(lines) or '|' not in lines[i + 1]:
                    # End of table, create it
                    self._create_table(doc, table_rows)
                    in_table = False

            # Bullet list
            elif re.match(r'^[\-\*\+]\s+', line):
                text = re.sub(r'^[\-\*\+]\s+', '', line).strip()
                text = self._clean_markdown_formatting(text)
                doc.add_paragraph(text, style='List Bullet')

            # Numbered list
            elif re.match(r'^\d+\.\s+', line):
                text = re.sub(r'^\d+\.\s+', '', line).strip()
                text = self._clean_markdown_formatting(text)
                doc.add_paragraph(text, style='List Number')

            # Horizontal rule
            elif line.strip() == '---':
                doc.add_paragraph('_' * 50)

            # Blockquote
            elif line.startswith('>'):
                text = line[1:].strip()
                text = self._clean_markdown_formatting(text)
                para = doc.add_paragraph(text)
                para.style = 'Intense Quote'

            # Regular paragraph
            elif line.strip():
                text = self._clean_markdown_formatting(line.strip())
                if text:
                    doc.add_paragraph(text)

            # Empty line
            else:
                pass  # Skip empty lines

            i += 1

    def _create_table(self, doc, table_rows):
        """Create a table in the Word document"""

        if not table_rows:
            return

        # Create table
        table = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        table.style = 'Light Grid Accent 1'

        # Fill table
        for row_idx, row_data in enumerate(table_rows):
            for col_idx, cell_data in enumerate(row_data):
                cell = table.rows[row_idx].cells[col_idx]
                cell_data = self._clean_markdown_formatting(cell_data)
                cell.text = cell_data

                # Bold first row (headers)
                if row_idx == 0:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            run.font.bold = True

    def _clean_markdown_formatting(self, text):
        """Remove markdown formatting from text"""

        # Bold
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'__(.+?)__', r'\1', text)

        # Italic
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'_(.+?)_', r'\1', text)

        # Inline code
        text = re.sub(r'`(.+?)`', r'\1', text)

        # Links [text](url)
        text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)

        # Remove checkmarks and other symbols that might not render well
        text = text.replace('✅', '[✓]')
        text = text.replace('❌', '[✗]')
        text = text.replace('⚠️', '[!]')

        return text

    def export_brd_to_word(self, brd_markdown: str, filename: str = None, metadata: dict = None) -> str:
        """
        Export BRD markdown to Word file

        Args:
            brd_markdown: The BRD content in markdown format
            filename: Optional custom filename (will add .docx extension)
            metadata: Optional metadata dict

        Returns:
            Path to the generated Word file
        """

        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            project_name = metadata.get('project_name', 'BRD') if metadata else 'BRD'
            # Clean filename
            clean_name = "".join(c for c in project_name if c.isalnum() or c in (' ', '-', '_')).strip()
            clean_name = clean_name.replace(' ', '_')
            filename = f"{clean_name}_{timestamp}"

        # Ensure .docx extension
        if not filename.endswith('.docx'):
            filename += '.docx'

        # Create output directory if it doesn't exist
        output_dir = 'outputs/exports'
        os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(output_dir, filename)

        # Generate Word document
        self.markdown_to_word(brd_markdown, output_path, metadata)

        print(f"✓ Word document exported to: {output_path}")
        return output_path


if __name__ == "__main__":
    # Test Word export
    print("Testing Word Exporter...")

    test_markdown = """
# Business Requirements Document

## Project Overview

This is a **test document** to demonstrate Word export capabilities.

### Features

- Professional formatting
- Tables support
- Lists
- And more!

| Feature | Status |
|---------|--------|
| PDF Export | Working |
| Word Export | Working |
| HTML Export | Working |

### Important Notes

> This is a blockquote with important information.

---

**End of test document**
"""

    test_metadata = {
        'project_name': 'Test Project',
        'tdf_id': 'TDF-TEST-001',
        'version': '1.0',
        'author': 'Test Author',
        'description': 'This is a test BRD for Word export'
    }

    exporter = WordExporter()
    word_path = exporter.export_brd_to_word(test_markdown, 'test_brd', test_metadata)

    print(f"\n✓ Word document generated: {word_path}")
