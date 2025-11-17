"""
Gradio Web Interface for AI-Driven BRD Generator
"""

import os
import gradio as gr
import joblib
from datetime import datetime

from src import config
from src.preprocessing import RequirementPreprocessor
from src.classifier import RequirementClassifier
from src.ambiguity import AmbiguityDetector
from src.brd_generator import BRDGenerator
from src.pdf_parser import PDFRequirementExtractor
from src.pdf_parser_enhanced import EnhancedPDFExtractor
from src.brd_template_enterprise import EnterpriseBRDGenerator
from src.exporters import PDFExporter, WordExporter


class BRDGeneratorApp:
    """Main application class"""

    def __init__(self):
        self.preprocessor = RequirementPreprocessor()
        self.ambiguity_detector = AmbiguityDetector()
        self.brd_generator = BRDGenerator()
        self.pdf_extractor = PDFRequirementExtractor()
        self.enhanced_pdf_extractor = EnhancedPDFExtractor()
        self.enterprise_brd_generator = EnterpriseBRDGenerator()
        self.pdf_exporter = PDFExporter()
        self.word_exporter = WordExporter()

        # Load models
        self.load_models()

    def load_models(self):
        """Load trained models"""
        try:
            print("Loading models...")

            self.binary_model = joblib.load(config.BINARY_MODEL_PATH)
            self.vectorizer = joblib.load(config.VECTORIZER_PATH)

            try:
                multiclass_data = joblib.load(config.MULTICLASS_MODEL_PATH)
                self.multiclass_model = multiclass_data['model']
                self.multiclass_vectorizer = multiclass_data['vectorizer']
                print("✓ All models loaded successfully")
            except:
                print("⚠️  Warning: Multi-class model not found. Only binary classification available.")
                self.multiclass_model = None
                self.multiclass_vectorizer = None

        except FileNotFoundError:
            print("✗ Models not found!")
            print("Please train models first: python train_models.py")
            raise

    def classify_requirement(self, text):
        """Classify a single requirement"""
        # Preprocess
        text_processed = self.preprocessor.preprocess(text)

        # Binary classification
        text_vec = self.vectorizer.transform([text_processed])
        is_nfr = self.binary_model.predict(text_vec)[0]

        result = {
            'text': text,
            'type': 'Non-Functional' if is_nfr else 'Functional',
            'is_nfr': bool(is_nfr),
            'subtype': None
        }

        # Multi-class classification for NFRs
        if is_nfr and self.multiclass_model is not None:
            text_vec_multi = self.multiclass_vectorizer.transform([text_processed])
            subtype = self.multiclass_model.predict(text_vec_multi)[0]
            result['subtype'] = subtype

        return result

    def process_requirements(
        self,
        requirements_text,
        project_name,
        project_description,
        stakeholders_text
    ):
        """Main processing pipeline"""

        if not requirements_text.strip():
            return "⚠️ Please enter at least one requirement.", ""

        # Parse input
        requirements = [r.strip() for r in requirements_text.split('\n') if r.strip()]

        if len(requirements) == 0:
            return "⚠️ No valid requirements found.", ""

        # Parse stakeholders
        stakeholders = None
        if stakeholders_text.strip():
            stakeholders = [s.strip() for s in stakeholders_text.split(',') if s.strip()]

        # Process each requirement
        processed_requirements = []

        for req_text in requirements:
            # Classify
            classification = self.classify_requirement(req_text)

            # Detect ambiguity
            ambiguity_analysis = self.ambiguity_detector.analyze_requirement(req_text)

            # Combine results
            processed_req = {
                **classification,
                **ambiguity_analysis
            }

            processed_requirements.append(processed_req)

        # Generate summary
        total = len(processed_requirements)
        functional = sum(1 for r in processed_requirements if not r['is_nfr'])
        nonfunctional = sum(1 for r in processed_requirements if r['is_nfr'])
        ambiguous = sum(1 for r in processed_requirements if r['has_issues'])
        clear = total - ambiguous

        summary = f"""## Processing Complete! ✓

**Total Requirements Analyzed:** {total}

| Category | Count | Percentage |
|----------|-------|------------|
| Functional Requirements | {functional} | {functional/total*100:.1f}% |
| Non-Functional Requirements | {nonfunctional} | {nonfunctional/total*100:.1f}% |
| Clear Requirements | {clear} ✓ | {clear/total*100:.1f}% |
| Ambiguous Requirements | {ambiguous} ⚠️ | {ambiguous/total*100:.1f}% |

"""

        # Add NFR breakdown
        if nonfunctional > 0:
            nfr_types = {}
            for r in processed_requirements:
                if r['is_nfr'] and r['subtype']:
                    nfr_types[r['subtype']] = nfr_types.get(r['subtype'], 0) + 1

            if nfr_types:
                summary += "\n**NFR Type Breakdown:**\n\n"
                for nfr_type, count in sorted(nfr_types.items(), key=lambda x: x[1], reverse=True):
                    summary += f"- {nfr_type}: {count}\n"

        # Generate BRD
        brd_document = self.brd_generator.generate(
            processed_requirements,
            project_name=project_name or "Untitled Project",
            project_description=project_description or "",
            stakeholders=stakeholders,
            include_statistics=True
        )

        return summary, brd_document

    def analyze_single_requirement(self, text):
        """Analyze a single requirement for demo"""

        if not text.strip():
            return "⚠️ Please enter a requirement.", "", ""

        # Classify
        classification = self.classify_requirement(text)

        # Detect ambiguity
        ambiguity_analysis = self.ambiguity_detector.analyze_requirement(text)

        # Format results
        classification_result = f"""### Classification Result

**Type:** {classification['type']}"""

        if classification['subtype']:
            classification_result += f"\n**Subtype:** {classification['subtype']}"

        ambiguity_result = f"""### Ambiguity Analysis

**Quality:** {ambiguity_analysis['quality']}
**Ambiguity Score:** {ambiguity_analysis['ambiguity_score']}/10
**Issues Detected:** {ambiguity_analysis['issue_count']}

"""

        if ambiguity_analysis['issues']:
            ambiguity_result += "**Details:**\n\n"
            for issue in ambiguity_analysis['issues']:
                ambiguity_result += f"- **[{issue['severity'].upper()}]** {issue['message']}\n"
                ambiguity_result += f"  - *Suggestion:* {issue['suggestion']}\n\n"
        else:
            ambiguity_result += "✓ No issues detected. This requirement is clear and specific."

        # Generate questions
        questions = self.ambiguity_detector.generate_questions(ambiguity_analysis['issues'])
        questions_result = "### Clarification Questions\n\n"

        if questions:
            for i, q in enumerate(questions, 1):
                questions_result += f"{i}. {q}\n"
        else:
            questions_result += "✓ No clarification needed."

        return classification_result, ambiguity_result, questions_result

    def process_pdf_upload(self, pdf_file):
        """Process uploaded PDF file and extract requirements"""

        if pdf_file is None:
            return "⚠️ Please upload a PDF file.", "", "", ""

        try:
            # Extract requirements from PDF
            print(f"Processing PDF: {pdf_file.name}")
            result = self.pdf_extractor.extract_from_pdf(pdf_file.name)

            # Format extraction info
            extraction_info = f"""### PDF Extraction Complete ✓

**File:** {os.path.basename(pdf_file.name)}

**Metadata Extracted:**
- Project Name: {result['metadata'].get('project_name', 'N/A')}
- Version: {result['metadata'].get('version', 'N/A')}
- Author: {result['metadata'].get('author', 'N/A')}
- Date: {result['metadata'].get('date', 'N/A')}

**Requirements Found:**
- Functional: {len(result['sections']['functional'])}
- Non-Functional: {len(result['sections']['non_functional'])}
- Other: {len(result['sections']['other'])}
- **Total: {result['total_count']}**

Click "Generate BRD from PDF" to process these requirements.
"""

            # Format requirements for display
            all_reqs_text = "\n".join(result['all_requirements'])

            # Get metadata fields
            project_name = result['metadata'].get('project_name', 'Extracted from PDF')
            project_desc = ""

            return extraction_info, all_reqs_text, project_name, project_desc

        except Exception as e:
            error_msg = f"✗ Error processing PDF: {str(e)}\n\nPlease ensure the PDF contains a valid BRD with requirements."
            return error_msg, "", "", ""

    def process_pdf_enhanced(self, pdf_file, use_enterprise_template):
        """Process PDF with enhanced extraction and optional enterprise template"""

        if pdf_file is None:
            return "⚠️ Please upload a PDF file.", ""

        try:
            print(f"🔍 Enhanced processing of PDF: {pdf_file.name}")

            # Extract comprehensive BRD data
            extracted_data = self.enhanced_pdf_extractor.extract_complete_brd(pdf_file.name)

            # Get all requirements
            all_requirements = extracted_data['requirements']['all']

            if not all_requirements:
                # Try to extract from functional/non-functional
                all_requirements = (
                    [r.get('user_story', '') for r in extracted_data['requirements']['functional'] if isinstance(r, dict)] +
                    extracted_data['requirements']['non_functional']
                )

            # Process requirements through ML pipeline
            processed_requirements = []

            for req_text in all_requirements:
                if isinstance(req_text, dict):
                    req_text = req_text.get('user_story', req_text.get('text', ''))

                if not req_text or len(req_text) < 10:
                    continue

                # Classify
                classification = self.classify_requirement(req_text)

                # Detect ambiguity
                ambiguity_analysis = self.ambiguity_detector.analyze_requirement(req_text)

                # Combine results
                processed_req = {
                    **classification,
                    **ambiguity_analysis
                }

                processed_requirements.append(processed_req)

            # Generate statistics
            total = len(processed_requirements)
            functional = sum(1 for r in processed_requirements if not r['is_nfr'])
            nonfunctional = sum(1 for r in processed_requirements if r['is_nfr'])
            ambiguous = sum(1 for r in processed_requirements if r['has_issues'])

            summary = f"""## Enhanced PDF Processing Complete! ✓

**File:** {os.path.basename(pdf_file.name)}

### 📋 Metadata Extracted:
- **Project:** {extracted_data['metadata'].get('description', 'N/A')}
- **TDF ID:** {extracted_data['metadata'].get('tdf_id', 'N/A')}
- **Version:** {extracted_data['metadata'].get('version', 'N/A')}
- **Author:** {extracted_data['metadata'].get('author', 'N/A')}
- **Date:** {extracted_data['metadata'].get('issue_date', 'N/A')}

### 👥 Stakeholders:
{len([sh for sh in extracted_data['stakeholders'] if len(sh.get('name', '')) < 50])} stakeholders found

### 📖 Glossary:
{len(extracted_data['glossary'])} terms extracted

### 📝 Requirements Analysis:
- **Total Requirements:** {total}
- **Functional:** {functional} ({functional/total*100:.1f}% if total > 0 else 0)
- **Non-Functional:** {nonfunctional} ({nonfunctional/total*100:.1f}% if total > 0 else 0)
- **Clear:** {total - ambiguous} ✓
- **Need Clarification:** {ambiguous} ⚠️

### 📊 Tables Extracted:
{len(extracted_data['tables'])} tables found across {len(set(t['page'] for t in extracted_data['tables']))} pages
"""

            # Generate BRD
            if use_enterprise_template:
                print("  Using Enterprise BRD Template...")
                brd_document = self.enterprise_brd_generator.generate_comprehensive_brd(
                    extracted_data,
                    processed_requirements
                )
            else:
                print("  Using Standard BRD Template...")
                # Use standard generator
                brd_document = self.brd_generator.generate(
                    processed_requirements,
                    project_name=extracted_data['metadata'].get('description', 'Extracted from PDF'),
                    project_description=extracted_data['business_scope'].get('future_state', ''),
                    stakeholders=[sh.get('name', '') for sh in extracted_data['stakeholders'][:5]],
                    include_statistics=True
                )

            return summary, brd_document

        except Exception as e:
            import traceback
            error_msg = f"✗ Error processing PDF: {str(e)}\n\n{traceback.format_exc()}\n\nPlease ensure the PDF contains a valid BRD."
            return error_msg, ""

    def export_to_pdf(self, brd_markdown, project_name):
        """Export BRD to PDF format"""

        if not brd_markdown or len(brd_markdown) < 100:
            return None

        try:
            # Extract metadata from markdown if available
            metadata = {
                'project_name': project_name or 'Business Requirements Document',
                'version': '1.0',
                'author': 'AI-Driven BRD Generator',
                'date': datetime.now().strftime('%B %d, %Y')
            }

            # Generate filename
            clean_name = "".join(c for c in project_name if c.isalnum() or c in (' ', '-', '_')).strip()
            clean_name = clean_name.replace(' ', '_') if clean_name else 'BRD'
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{clean_name}_{timestamp}.pdf"

            # Export to PDF
            pdf_path = self.pdf_exporter.export_brd_to_pdf(
                brd_markdown,
                filename=filename,
                metadata=metadata
            )

            return pdf_path

        except Exception as e:
            print(f"✗ PDF export error: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def export_to_word(self, brd_markdown, project_name):
        """Export BRD to Word format"""

        if not brd_markdown or len(brd_markdown) < 100:
            return None

        try:
            # Extract metadata from markdown if available
            metadata = {
                'project_name': project_name or 'Business Requirements Document',
                'version': '1.0',
                'author': 'AI-Driven BRD Generator',
                'date': datetime.now().strftime('%B %d, %Y')
            }

            # Generate filename
            clean_name = "".join(c for c in project_name if c.isalnum() or c in (' ', '-', '_')).strip()
            clean_name = clean_name.replace(' ', '_') if clean_name else 'BRD'
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{clean_name}_{timestamp}.docx"

            # Export to Word
            word_path = self.word_exporter.export_brd_to_word(
                brd_markdown,
                filename=filename,
                metadata=metadata
            )

            return word_path

        except Exception as e:
            print(f"✗ Word export error: {str(e)}")
            import traceback
            traceback.print_exc()
            return None


def create_interface():
    """Create Gradio interface"""

    # Initialize app
    app = BRDGeneratorApp()

    # Custom CSS
    custom_css = """
    .gradio-container {
        font-family: 'Helvetica Neue', Arial, sans-serif;
    }
    .gr-button-primary {
        background-color: #2563eb !important;
    }
    """

    # Create interface
    with gr.Blocks(title="AI-Driven BRD Generator", css=custom_css, theme=gr.themes.Soft()) as demo:

        gr.Markdown("""
        # 🤖 AI-Driven Business Requirements Document Generator

        Automatically classify software requirements, detect ambiguities, and generate professional BRDs.

        **Developed by:** Sahab AlHumaed | **Supervisor:** Dr. Khaled Eskaf
        """)

        with gr.Tabs():

            # Tab 1: Full BRD Generation
            with gr.Tab("📄 Generate BRD"):
                gr.Markdown("### Enter your requirements (one per line)")

                with gr.Row():
                    with gr.Column(scale=2):
                        requirements_input = gr.Textbox(
                            label="Requirements",
                            placeholder="Example:\nThe system shall authenticate users via username and password.\nThe application should respond quickly to user actions.\nUser data must be encrypted.",
                            lines=15
                        )

                        project_name_input = gr.Textbox(
                            label="Project Name",
                            value="My Project"
                        )

                        project_desc_input = gr.Textbox(
                            label="Project Description (optional)",
                            placeholder="Brief description of your project...",
                            lines=2
                        )

                        stakeholders_input = gr.Textbox(
                            label="Stakeholders (comma-separated, optional)",
                            placeholder="Product Manager, Development Team, QA Team"
                        )

                        generate_btn = gr.Button("🚀 Generate BRD", variant="primary", size="lg")

                    with gr.Column(scale=2):
                        summary_output = gr.Markdown(label="Summary")
                        brd_output = gr.Markdown(label="Generated BRD")

                        gr.Markdown("### 📥 Export Options")
                        with gr.Row():
                            export_pdf_btn = gr.Button("📄 Export as PDF", size="sm")
                            export_word_btn = gr.Button("📝 Export as Word", size="sm")

                        with gr.Row():
                            pdf_download = gr.File(label="PDF Download")
                            word_download = gr.File(label="Word Download")

                generate_btn.click(
                    fn=app.process_requirements,
                    inputs=[requirements_input, project_name_input, project_desc_input, stakeholders_input],
                    outputs=[summary_output, brd_output]
                )

                # Export button handlers
                export_pdf_btn.click(
                    fn=app.export_to_pdf,
                    inputs=[brd_output, project_name_input],
                    outputs=[pdf_download]
                )

                export_word_btn.click(
                    fn=app.export_to_word,
                    inputs=[brd_output, project_name_input],
                    outputs=[word_download]
                )

                # Examples
                gr.Examples(
                    examples=[
                        [
                            "The system shall authenticate users via username and password.\nThe application should respond quickly to user actions.\nUser data must be encrypted using AES-256.\nThe interface should be user-friendly.\nThe system shall support at least 1000 concurrent users.\nThe application must be available 99.9% of the time.",
                            "E-Commerce Platform",
                            "A web-based e-commerce system for online shopping",
                            "Product Manager, Dev Team, QA Team"
                        ]
                    ],
                    inputs=[requirements_input, project_name_input, project_desc_input, stakeholders_input]
                )

            # Tab 2: Single Requirement Analysis
            with gr.Tab("🔍 Analyze Single Requirement"):
                gr.Markdown("### Test individual requirements")

                single_req_input = gr.Textbox(
                    label="Enter a requirement",
                    placeholder="The system should be fast and user-friendly...",
                    lines=3
                )

                analyze_btn = gr.Button("🔎 Analyze", variant="primary")

                with gr.Row():
                    classification_output = gr.Markdown(label="Classification")
                    ambiguity_output = gr.Markdown(label="Ambiguity Analysis")

                questions_output = gr.Markdown(label="Clarification Questions")

                analyze_btn.click(
                    fn=app.analyze_single_requirement,
                    inputs=[single_req_input],
                    outputs=[classification_output, ambiguity_output, questions_output]
                )

                # Examples
                gr.Examples(
                    examples=[
                        ["The system shall authenticate users via username and password."],
                        ["The application should respond quickly to user actions."],
                        ["It must be user-friendly and easy to use."],
                        ["Response time must be less than 2 seconds for 95% of requests."],
                    ],
                    inputs=[single_req_input]
                )

            # Tab 3: PDF Upload
            with gr.Tab("📤 Upload PDF"):
                gr.Markdown("""
                ### Upload Existing BRD PDF

                Upload a PDF BRD document to automatically extract and process requirements.

                **✨ NEW: Enhanced Extraction** extracts comprehensive BRD sections including:
                - Stakeholders & Approvals
                - Glossary of Terms
                - Business Scope (AS-IS, TO-BE, Within/Out of Scope)
                - Change Impact Analysis
                - Compliance & Regulatory info
                - All tables and structured data
                """)

                with gr.Row():
                    with gr.Column(scale=1):
                        pdf_upload = gr.File(
                            label="Upload PDF File",
                            file_types=[".pdf"],
                            type="filepath"
                        )

                        use_enhanced_extraction = gr.Checkbox(
                            label="✨ Use Enhanced Extraction (with Enterprise BRD Template)",
                            value=True,
                            info="Extracts stakeholders, glossary, business scope, and more structured sections"
                        )

                        extract_btn_enhanced = gr.Button("🚀 Process PDF with Enhanced Extraction", variant="primary", size="lg")

                        gr.Markdown("---")
                        gr.Markdown("**OR use basic extraction:**")

                        extract_btn = gr.Button("📋 Extract Requirements Only (Basic)", size="sm")

                        extraction_output = gr.Markdown(label="Extraction Results")

                    with gr.Column(scale=1):
                        pdf_requirements_output = gr.Textbox(
                            label="Extracted Requirements",
                            lines=15,
                            placeholder="Requirements will appear here after extraction..."
                        )

                        pdf_project_name = gr.Textbox(
                            label="Project Name (from PDF)",
                            placeholder="Auto-filled from PDF metadata"
                        )

                        pdf_project_desc = gr.Textbox(
                            label="Project Description",
                            placeholder="Add description if needed...",
                            lines=2
                        )

                        pdf_stakeholders_hidden = gr.Textbox(
                            value="",
                            visible=False
                        )

                        generate_from_pdf_btn = gr.Button("🚀 Generate BRD from PDF", variant="primary", size="lg")

                # Output section
                gr.Markdown("---")
                gr.Markdown("### Generated BRD")

                with gr.Row():
                    pdf_summary_output = gr.Markdown(label="Summary")

                with gr.Row():
                    pdf_brd_output = gr.Markdown(label="Generated BRD Document")

                gr.Markdown("### 📥 Export Options")
                with gr.Row():
                    pdf_export_pdf_btn = gr.Button("📄 Export as PDF", size="sm")
                    pdf_export_word_btn = gr.Button("📝 Export as Word", size="sm")

                with gr.Row():
                    pdf_pdf_download = gr.File(label="PDF Download")
                    pdf_word_download = gr.File(label="Word Download")

                # Connect buttons
                # Enhanced extraction button
                extract_btn_enhanced.click(
                    fn=app.process_pdf_enhanced,
                    inputs=[pdf_upload, use_enhanced_extraction],
                    outputs=[pdf_summary_output, pdf_brd_output]
                )

                # Basic extraction button
                extract_btn.click(
                    fn=app.process_pdf_upload,
                    inputs=[pdf_upload],
                    outputs=[extraction_output, pdf_requirements_output, pdf_project_name, pdf_project_desc]
                )

                # Generate from basic extraction
                generate_from_pdf_btn.click(
                    fn=app.process_requirements,
                    inputs=[pdf_requirements_output, pdf_project_name, pdf_project_desc, pdf_stakeholders_hidden],
                    outputs=[pdf_summary_output, pdf_brd_output]
                )

                # PDF tab export handlers
                pdf_export_pdf_btn.click(
                    fn=app.export_to_pdf,
                    inputs=[pdf_brd_output, pdf_project_name],
                    outputs=[pdf_pdf_download]
                )

                pdf_export_word_btn.click(
                    fn=app.export_to_word,
                    inputs=[pdf_brd_output, pdf_project_name],
                    outputs=[pdf_word_download]
                )

            # Tab 4: About
            with gr.Tab("ℹ️ About"):
                gr.Markdown("""
                ## About This Tool

                This AI-driven framework automates the gathering and documentation of business requirements using:

                - **Machine Learning Classification**: SVM, Naive Bayes, Logistic Regression
                - **NLP Preprocessing**: TF-IDF vectorization, lemmatization
                - **Ambiguity Detection**: Rule-based analysis of vague terms, weak modals, missing metrics
                - **Automated BRD Generation**: Professional document templates

                ### Features

                ✅ **PDF Upload Support**: Extract requirements from existing BRD PDFs
                ✅ **Binary Classification**: Functional vs Non-Functional Requirements
                ✅ **Multi-class Classification**: 11 NFR subtypes (Security, Usability, Performance, etc.)
                ✅ **Ambiguity Detection**: Identifies vague, unclear, or incomplete requirements
                ✅ **Question Generation**: Suggests clarifications for stakeholders
                ✅ **Professional BRD Output**: Industry-standard document format

                ### Project Information

                **Author:** Sahab AlHumaed
                **Degree:** Master of Science in Artificial Intelligence
                **Institution:** Midocean University UAE
                **Supervisor:** Dr. Khaled Eskaf

                ### Datasets Used

                - PROMISE_exp (965 requirements)
                - Training Accuracy: ~85% (Binary), ~72% (Multi-class)

                ### Technology Stack

                - Python 3.8+
                - scikit-learn, NLTK
                - Gradio for UI
                - TF-IDF + SVM for classification

                ---

                **Version:** 1.0.0 | **Generated:** """ + datetime.now().strftime('%Y-%m-%d'))

    return demo


if __name__ == "__main__":
    print("=" * 80)
    print("AI-DRIVEN BRD GENERATOR")
    print("=" * 80)
    print()

    try:
        demo = create_interface()
        print("✓ Interface created successfully")
        print("\nLaunching web application...")
        print("Access the app at: http://localhost:7860")
        print()

        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False
        )

    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nMake sure you have:")
        print("1. Installed dependencies: pip install -r requirements.txt")
        print("2. Downloaded dataset: python download_dataset.py")
        print("3. Trained models: python train_models.py")
