"""
Quick demo of the AI-Driven BRD Generator
Tests all components without launching web interface
"""

from src import RequirementClassifier, AmbiguityDetector, BRDGenerator
import joblib

print("="*80)
print("AI-DRIVEN BRD GENERATOR - QUICK DEMO")
print("="*80)
print()

# Test requirements
test_requirements = [
    "The system shall authenticate users via username and password.",
    "The application should respond quickly to user actions.",
    "User data must be encrypted using AES-256 encryption.",
    "The interface should be user-friendly and intuitive.",
    "The system shall support at least 1000 concurrent users.",
]

print("🧪 Testing with 5 sample requirements...")
print()

# Load models
print("Step 1: Loading trained models...")
try:
    binary_model = joblib.load('models/binary_classifier.pkl')
    vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
    multiclass_data = joblib.load('models/multiclass_classifier.pkl')
    multiclass_model = multiclass_data['model']
    multiclass_vectorizer = multiclass_data['vectorizer']
    print("✓ All models loaded\n")
except Exception as e:
    print(f"✗ Error loading models: {e}")
    print("Please run: python train_models.py")
    exit(1)

# Initialize components
from src.preprocessing import RequirementPreprocessor
preprocessor = RequirementPreprocessor(download_nltk_data=False)
ambiguity_detector = AmbiguityDetector()
brd_generator = BRDGenerator()

print("Step 2: Analyzing requirements...\n")
print("-"*80)

processed_requirements = []

for i, req_text in enumerate(test_requirements, 1):
    print(f"\n[{i}] {req_text}")
    print("-"*80)

    # Preprocess
    text_processed = preprocessor.preprocess(req_text)

    # Binary classification
    text_vec = vectorizer.transform([text_processed])
    is_nfr = binary_model.predict(text_vec)[0]

    req_type = 'Non-Functional' if is_nfr else 'Functional'
    print(f"    Classification: {req_type}")

    # Multi-class if NFR
    subtype = None
    if is_nfr:
        text_vec_multi = multiclass_vectorizer.transform([text_processed])
        subtype = multiclass_model.predict(text_vec_multi)[0]
        print(f"    NFR Type: {subtype}")

    # Ambiguity detection
    ambiguity_result = ambiguity_detector.analyze_requirement(req_text)
    print(f"    Quality: {ambiguity_result['quality']} (Score: {ambiguity_result['ambiguity_score']}/10)")
    print(f"    Issues: {ambiguity_result['issue_count']}")

    if ambiguity_result['issues']:
        for issue in ambiguity_result['issues'][:2]:  # Show first 2 issues
            print(f"      • {issue['message']}")

    # Store processed requirement
    processed_requirements.append({
        'text': req_text,
        'type': req_type,
        'is_nfr': bool(is_nfr),
        'subtype': subtype,
        **ambiguity_result
    })

print("\n" + "="*80)
print("Step 3: Generating BRD Document...")
print("="*80)

# Generate BRD
brd_doc = brd_generator.generate(
    processed_requirements,
    project_name="Demo E-Commerce System",
    project_description="A web-based e-commerce platform",
    stakeholders=["Product Manager", "Dev Team", "QA Team"]
)

# Save BRD
output_file = brd_generator.save_to_file(brd_doc, "demo_brd.md")

print(f"\n✓ BRD generated and saved!")
print()

# Summary statistics
total = len(processed_requirements)
functional = sum(1 for r in processed_requirements if not r['is_nfr'])
nonfunctional = sum(1 for r in processed_requirements if r['is_nfr'])
ambiguous = sum(1 for r in processed_requirements if r['has_issues'])

print("="*80)
print("SUMMARY")
print("="*80)
print(f"Total Requirements: {total}")
print(f"Functional: {functional} ({functional/total*100:.1f}%)")
print(f"Non-Functional: {nonfunctional} ({nonfunctional/total*100:.1f}%)")
print(f"Clear: {total-ambiguous} ({(total-ambiguous)/total*100:.1f}%)")
print(f"Ambiguous: {ambiguous} ({ambiguous/total*100:.1f}%)")
print()

# NFR breakdown
nfr_types = {}
for r in processed_requirements:
    if r['is_nfr'] and r['subtype']:
        nfr_types[r['subtype']] = nfr_types.get(r['subtype'], 0) + 1

if nfr_types:
    print("NFR Type Breakdown:")
    for nfr_type, count in sorted(nfr_types.items()):
        print(f"  • {nfr_type}: {count}")

print()
print("="*80)
print("✅ DEMO COMPLETE!")
print("="*80)
print()
print("Generated Files:")
print(f"  • {output_file}")
print()
print("Next Steps:")
print("  1. Review generated BRD: cat outputs/demo_brd.md")
print("  2. Launch web interface: python app.py")
print("  3. Test with more requirements!")
print()
