"""
PDF Exporter - Convert BRD Markdown to professional PDF
"""

import markdown2
from weasyprint import HTML, CSS
from datetime import datetime
import os


class PDFExporter:
    """Export BRD documents to PDF format"""

    def __init__(self):
        self.css_template = """
        @page {
            size: A4;
            margin: 2.5cm;
            @top-center {
                content: "Business Requirements Document";
                font-family: Arial, sans-serif;
                font-size: 10pt;
                color: #666;
            }
            @bottom-right {
                content: "Page " counter(page) " of " counter(pages);
                font-family: Arial, sans-serif;
                font-size: 10pt;
                color: #666;
            }
        }

        body {
            font-family: 'Arial', 'Helvetica', sans-serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #333;
        }

        h1 {
            color: #1a5490;
            font-size: 24pt;
            margin-top: 0;
            margin-bottom: 20pt;
            border-bottom: 3pt solid #1a5490;
            padding-bottom: 10pt;
        }

        h2 {
            color: #1a5490;
            font-size: 18pt;
            margin-top: 20pt;
            margin-bottom: 12pt;
            border-bottom: 1pt solid #ccc;
            padding-bottom: 5pt;
        }

        h3 {
            color: #2c5aa0;
            font-size: 14pt;
            margin-top: 15pt;
            margin-bottom: 10pt;
        }

        h4 {
            color: #444;
            font-size: 12pt;
            margin-top: 12pt;
            margin-bottom: 8pt;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15pt 0;
            font-size: 10pt;
        }

        th {
            background-color: #1a5490;
            color: white;
            padding: 10pt;
            text-align: left;
            font-weight: bold;
        }

        td {
            border: 1pt solid #ddd;
            padding: 8pt;
        }

        tr:nth-child(even) {
            background-color: #f9f9f9;
        }

        tr:hover {
            background-color: #f0f0f0;
        }

        ul, ol {
            margin: 10pt 0;
            padding-left: 25pt;
        }

        li {
            margin: 5pt 0;
        }

        p {
            margin: 10pt 0;
            text-align: justify;
        }

        blockquote {
            margin: 15pt 20pt;
            padding: 10pt 15pt;
            background-color: #f5f5f5;
            border-left: 4pt solid #1a5490;
            font-style: italic;
        }

        code {
            background-color: #f4f4f4;
            padding: 2pt 5pt;
            border-radius: 3pt;
            font-family: 'Courier New', monospace;
            font-size: 9pt;
        }

        pre {
            background-color: #f4f4f4;
            padding: 10pt;
            border-radius: 5pt;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 9pt;
        }

        hr {
            border: none;
            border-top: 1pt solid #ddd;
            margin: 20pt 0;
        }

        .cover-page {
            text-align: center;
            padding-top: 100pt;
        }

        .cover-title {
            font-size: 28pt;
            color: #1a5490;
            font-weight: bold;
            margin-bottom: 20pt;
        }

        .cover-subtitle {
            font-size: 18pt;
            color: #666;
            margin-bottom: 40pt;
        }

        .cover-info {
            font-size: 12pt;
            color: #444;
            line-height: 2;
        }

        .page-break {
            page-break-after: always;
        }

        .warning {
            background-color: #fff3cd;
            border-left: 4pt solid #ffc107;
            padding: 10pt;
            margin: 10pt 0;
        }

        .success {
            background-color: #d4edda;
            border-left: 4pt solid #28a745;
            padding: 10pt;
            margin: 10pt 0;
        }

        .info {
            background-color: #d1ecf1;
            border-left: 4pt solid #17a2b8;
            padding: 10pt;
            margin: 10pt 0;
        }
        """

    def markdown_to_pdf(self, markdown_content: str, output_path: str, metadata: dict = None) -> str:
        """
        Convert Markdown BRD to PDF

        Args:
            markdown_content: Markdown text of the BRD
            output_path: Path where PDF should be saved
            metadata: Optional metadata (project name, author, etc.)

        Returns:
            Path to the generated PDF file
        """

        # Convert markdown to HTML
        html_content = markdown2.markdown(
            markdown_content,
            extras=['tables', 'fenced-code-blocks', 'header-ids', 'task_list']
        )

        # Add cover page if metadata provided
        if metadata:
            cover_html = self._generate_cover_page(metadata)
            html_content = cover_html + '<div class="page-break"></div>' + html_content

        # Wrap in HTML structure
        full_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{metadata.get('project_name', 'Business Requirements Document') if metadata else 'BRD'}</title>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """

        # Convert HTML to PDF
        HTML(string=full_html).write_pdf(
            output_path,
            stylesheets=[CSS(string=self.css_template)]
        )

        return output_path

    def _generate_cover_page(self, metadata: dict) -> str:
        """Generate HTML for cover page"""

        project_name = metadata.get('project_name', 'Business Requirements Document')
        tdf_id = metadata.get('tdf_id', '')
        version = metadata.get('version', '1.0')
        author = metadata.get('author', 'N/A')
        date = metadata.get('date', datetime.now().strftime('%B %d, %Y'))
        description = metadata.get('description', '')

        cover_html = f"""
        <div class="cover-page">
            <div class="cover-title">
                Business Requirements Document
            </div>
            <div class="cover-subtitle">
                {project_name}
            </div>
            {f'<div class="cover-subtitle" style="font-size: 14pt;">{tdf_id}</div>' if tdf_id else ''}
            {f'<p style="font-size: 12pt; color: #666; margin: 20pt 40pt;">{description}</p>' if description else ''}
            <div class="cover-info" style="margin-top: 60pt;">
                <p><strong>Version:</strong> {version}</p>
                <p><strong>Author:</strong> {author}</p>
                <p><strong>Date:</strong> {date}</p>
                <p><strong>Generated:</strong> {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
            </div>
        </div>
        """

        return cover_html

    def export_brd_to_pdf(self, brd_markdown: str, filename: str = None, metadata: dict = None) -> str:
        """
        Export BRD markdown to PDF file

        Args:
            brd_markdown: The BRD content in markdown format
            filename: Optional custom filename (will add .pdf extension)
            metadata: Optional metadata dict

        Returns:
            Path to the generated PDF file
        """

        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            project_name = metadata.get('project_name', 'BRD') if metadata else 'BRD'
            # Clean filename
            clean_name = "".join(c for c in project_name if c.isalnum() or c in (' ', '-', '_')).strip()
            clean_name = clean_name.replace(' ', '_')
            filename = f"{clean_name}_{timestamp}"

        # Ensure .pdf extension
        if not filename.endswith('.pdf'):
            filename += '.pdf'

        # Create output directory if it doesn't exist
        output_dir = 'outputs/exports'
        os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(output_dir, filename)

        # Generate PDF
        self.markdown_to_pdf(brd_markdown, output_path, metadata)

        print(f"✓ PDF exported to: {output_path}")
        return output_path


if __name__ == "__main__":
    # Test PDF export
    print("Testing PDF Exporter...")

    test_markdown = """
# Business Requirements Document

## Project Overview

This is a **test document** to demonstrate PDF export capabilities.

### Features

- Professional formatting
- Tables support
- Code blocks
- And more!

| Feature | Status |
|---------|--------|
| PDF Export | ✅ Working |
| Word Export | ✅ Working |
| HTML Export | ✅ Working |

### Code Example

```python
def hello_world():
    print("Hello, BRD!")
```

> This is a blockquote with important information.

---

**End of test document**
"""

    test_metadata = {
        'project_name': 'Test Project',
        'tdf_id': 'TDF-TEST-001',
        'version': '1.0',
        'author': 'Test Author',
        'description': 'This is a test BRD for PDF export'
    }

    exporter = PDFExporter()
    pdf_path = exporter.export_brd_to_pdf(test_markdown, 'test_brd', test_metadata)

    print(f"\n✓ PDF generated: {pdf_path}")
