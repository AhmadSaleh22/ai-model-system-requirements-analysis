"""
Test script to process extracted PDF requirements through the BRD Generator
"""

import sys
from src.preprocessing import RequirementPreprocessor
from src.classifier import RequirementClassifier
from src.ambiguity import AmbiguityDetector
from src.brd_generator import BRDGenerator
from src import config
import joblib

def test_extracted_requirements():
    """Test the extracted requirements from PDF"""

    print("=" * 80)
    print("Testing Extracted Requirements from PDF")
    print("=" * 80)
    print()

    # Read extracted requirements
    with open('test_extracted_requirements.txt', 'r') as f:
        requirements = [line.strip() for line in f.readlines() if line.strip()]

    print(f"Total requirements extracted: {len(requirements)}")
    print()

    # Initialize components
    print("Loading models...")
    try:
        preprocessor = RequirementPreprocessor()
        ambiguity_detector = AmbiguityDetector()
        brd_generator = BRDGenerator()

        # Load models
        binary_model = joblib.load(config.BINARY_MODEL_PATH)
        vectorizer = joblib.load(config.VECTORIZER_PATH)

        try:
            multiclass_data = joblib.load(config.MULTICLASS_MODEL_PATH)
            multiclass_model = multiclass_data['model']
            multiclass_vectorizer = multiclass_data['vectorizer']
            print("✓ All models loaded successfully")
        except:
            print("⚠️  Multi-class model not found. Only binary classification available.")
            multiclass_model = None
            multiclass_vectorizer = None

    except FileNotFoundError as e:
        print(f"✗ Error loading models: {e}")
        print("Please train models first: python train_models.py")
        return

    print()
    print("-" * 80)
    print("PROCESSING REQUIREMENTS")
    print("-" * 80)
    print()

    # Process each requirement
    processed_requirements = []

    for idx, req_text in enumerate(requirements, 1):
        print(f"\n[{idx}/{len(requirements)}] Processing: {req_text[:70]}...")

        # Preprocess
        text_processed = preprocessor.preprocess(req_text)

        # Binary classification
        text_vec = vectorizer.transform([text_processed])
        is_nfr = binary_model.predict(text_vec)[0]

        result = {
            'text': req_text,
            'type': 'Non-Functional' if is_nfr else 'Functional',
            'is_nfr': bool(is_nfr),
            'subtype': None
        }

        # Multi-class classification for NFRs
        if is_nfr and multiclass_model is not None:
            text_vec_multi = multiclass_vectorizer.transform([text_processed])
            subtype = multiclass_model.predict(text_vec_multi)[0]
            result['subtype'] = subtype

        # Detect ambiguity
        ambiguity_analysis = ambiguity_detector.analyze_requirement(req_text)

        # Combine results
        processed_req = {
            **result,
            **ambiguity_analysis
        }

        processed_requirements.append(processed_req)

        # Print analysis
        print(f"  → Type: {result['type']}")
        if result['subtype']:
            print(f"  → Subtype: {result['subtype']}")
        print(f"  → Quality: {ambiguity_analysis['quality']}")
        print(f"  → Ambiguity Score: {ambiguity_analysis['ambiguity_score']}/10")

        if ambiguity_analysis['has_issues']:
            print(f"  ⚠️  Issues: {ambiguity_analysis['issue_count']}")
            for issue in ambiguity_analysis['issues']:
                print(f"      - [{issue['severity'].upper()}] {issue['message']}")

    # Generate statistics
    print()
    print("=" * 80)
    print("STATISTICS")
    print("=" * 80)

    total = len(processed_requirements)
    functional = sum(1 for r in processed_requirements if not r['is_nfr'])
    nonfunctional = sum(1 for r in processed_requirements if r['is_nfr'])
    ambiguous = sum(1 for r in processed_requirements if r['has_issues'])
    clear = total - ambiguous

    print(f"\nTotal Requirements: {total}")
    print(f"Functional: {functional} ({functional/total*100:.1f}%)")
    print(f"Non-Functional: {nonfunctional} ({nonfunctional/total*100:.1f}%)")
    print(f"Clear: {clear} ({clear/total*100:.1f}%)")
    print(f"Ambiguous: {ambiguous} ({ambiguous/total*100:.1f}%)")

    # NFR breakdown
    if nonfunctional > 0:
        print("\nNon-Functional Requirement Types:")
        nfr_types = {}
        for r in processed_requirements:
            if r['is_nfr'] and r['subtype']:
                nfr_types[r['subtype']] = nfr_types.get(r['subtype'], 0) + 1

        for nfr_type, count in sorted(nfr_types.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {nfr_type}: {count}")

    # Generate BRD
    print()
    print("=" * 80)
    print("GENERATING BRD DOCUMENT")
    print("=" * 80)
    print()

    brd_document = brd_generator.generate(
        processed_requirements,
        project_name="Enhancement of Total Loss Notification Workflow",
        project_description="Digital consent workflow for Total Loss claims, enabling customers to approve or reject decisions via secure SMS link.",
        stakeholders=["Motor Underwriting Director", "Business Development", "Claims Operations", "Vendor Salvage"],
        include_statistics=True
    )

    # Save BRD
    output_file = "outputs/generated_brd_from_pdf.md"
    with open(output_file, 'w') as f:
        f.write(brd_document)

    print(f"✓ BRD generated and saved to: {output_file}")
    print()

    # Print preview
    print("=" * 80)
    print("BRD PREVIEW (First 2000 characters)")
    print("=" * 80)
    print(brd_document[:2000])
    print("\n... (see full document in output file)")

    return processed_requirements

if __name__ == "__main__":
    test_extracted_requirements()
