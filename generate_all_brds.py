"""
Batch BRD Generator for Multiple Domains
Generates BRDs for all test requirement files
"""

import os
import glob
from src import RequirementClassifier, AmbiguityDetector, BRDGenerator
from src.preprocessing import RequirementPreprocessor
import joblib

print("="*80)
print("BATCH BRD GENERATOR - 5 DOMAINS")
print("="*80)
print()

# Load models
print("Loading trained models...")
try:
    binary_model = joblib.load('models/binary_classifier.pkl')
    vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
    multiclass_data = joblib.load('models/multiclass_classifier.pkl')
    multiclass_model = multiclass_data['model']
    multiclass_vectorizer = multiclass_data['vectorizer']
    print("✓ Models loaded\n")
except Exception as e:
    print(f"✗ Error: {e}")
    print("Please run: python train_models.py")
    exit(1)

# Initialize components
preprocessor = RequirementPreprocessor(download_nltk_data=False)
ambiguity_detector = AmbiguityDetector()
brd_generator = BRDGenerator()

# Domain configurations
domains = [
    {
        'file': 'test_requirements/1_ecommerce.txt',
        'name': 'E-Commerce Platform',
        'description': 'A comprehensive online shopping platform with payment processing and order management',
        'stakeholders': ['Product Manager', 'Development Team', 'UX Designer', 'Security Team'],
        'output': 'outputs/BRD_ECommerce.md'
    },
    {
        'file': 'test_requirements/2_healthcare.txt',
        'name': 'Healthcare Management System',
        'description': 'Electronic health records and patient management system for hospitals',
        'stakeholders': ['Hospital Administrator', 'Medical Director', 'IT Team', 'Compliance Officer'],
        'output': 'outputs/BRD_Healthcare.md'
    },
    {
        'file': 'test_requirements/3_banking.txt',
        'name': 'Online Banking Application',
        'description': 'Secure online banking platform with transactions, payments, and account management',
        'stakeholders': ['Bank Manager', 'Security Officer', 'IT Director', 'Compliance Team'],
        'output': 'outputs/BRD_Banking.md'
    },
    {
        'file': 'test_requirements/4_rideshare.txt',
        'name': 'Ride-Sharing Mobile App',
        'description': 'Mobile application connecting riders with drivers for on-demand transportation',
        'stakeholders': ['Product Owner', 'Mobile Dev Team', 'Operations Manager', 'QA Team'],
        'output': 'outputs/BRD_RideShare.md'
    },
    {
        'file': 'test_requirements/5_smarthome.txt',
        'name': 'IoT Smart Home System',
        'description': 'Connected home automation system with device control and monitoring',
        'stakeholders': ['IoT Architect', 'Hardware Team', 'Mobile Team', 'Security Specialist'],
        'output': 'outputs/BRD_SmartHome.md'
    }
]

# Statistics collector
all_stats = []

# Process each domain
for i, domain in enumerate(domains, 1):
    print(f"\n{'='*80}")
    print(f"[{i}/5] Processing: {domain['name']}")
    print('='*80)

    # Read requirements file
    try:
        with open(domain['file'], 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"✗ File not found: {domain['file']}")
        continue

    # Extract requirements (skip comments and section headers)
    requirements = []
    for line in content.split('\n'):
        line = line.strip()
        if line and not line.startswith('#') and not line.startswith('##'):
            requirements.append(line)

    print(f"Found {len(requirements)} requirements")

    # Process each requirement
    processed_requirements = []

    for req_text in requirements:
        # Preprocess
        text_processed = preprocessor.preprocess(req_text)

        # Binary classification
        text_vec = vectorizer.transform([text_processed])
        is_nfr = binary_model.predict(text_vec)[0]

        req_type = 'Non-Functional' if is_nfr else 'Functional'

        # Multi-class if NFR
        subtype = None
        if is_nfr:
            text_vec_multi = multiclass_vectorizer.transform([text_processed])
            subtype = multiclass_model.predict(text_vec_multi)[0]

        # Ambiguity detection
        ambiguity_result = ambiguity_detector.analyze_requirement(req_text)

        # Store processed requirement
        processed_requirements.append({
            'text': req_text,
            'type': req_type,
            'is_nfr': bool(is_nfr),
            'subtype': subtype,
            **ambiguity_result
        })

    # Calculate statistics
    total = len(processed_requirements)
    functional = sum(1 for r in processed_requirements if not r['is_nfr'])
    nonfunctional = sum(1 for r in processed_requirements if r['is_nfr'])
    ambiguous = sum(1 for r in processed_requirements if r['has_issues'])
    clear = total - ambiguous

    # NFR breakdown
    nfr_types = {}
    for r in processed_requirements:
        if r['is_nfr'] and r['subtype']:
            nfr_types[r['subtype']] = nfr_types.get(r['subtype'], 0) + 1

    stats = {
        'domain': domain['name'],
        'total': total,
        'functional': functional,
        'nonfunctional': nonfunctional,
        'clear': clear,
        'ambiguous': ambiguous,
        'nfr_types': nfr_types
    }
    all_stats.append(stats)

    # Print summary
    print(f"\nStatistics:")
    print(f"  Total: {total}")
    print(f"  Functional: {functional} ({functional/total*100:.1f}%)")
    print(f"  Non-Functional: {nonfunctional} ({nonfunctional/total*100:.1f}%)")
    print(f"  Clear: {clear} ({clear/total*100:.1f}%)")
    print(f"  Ambiguous: {ambiguous} ({ambiguous/total*100:.1f}%)")

    if nfr_types:
        print(f"\n  NFR Types:")
        for nfr_type, count in sorted(nfr_types.items(), key=lambda x: x[1], reverse=True):
            print(f"    • {nfr_type}: {count}")

    # Generate BRD
    brd_doc = brd_generator.generate(
        processed_requirements,
        project_name=domain['name'],
        project_description=domain['description'],
        stakeholders=domain['stakeholders'],
        include_statistics=True
    )

    # Save BRD
    with open(domain['output'], 'w') as f:
        f.write(brd_doc)

    print(f"\n✓ BRD saved to: {domain['output']}")

# Generate summary report
print("\n" + "="*80)
print("GENERATION COMPLETE - SUMMARY")
print("="*80)
print()

# Summary table
print("Domain Comparison:")
print("-"*80)
print(f"{'Domain':<30} {'Total':<8} {'FR':<8} {'NFR':<8} {'Clear':<8} {'Ambig':<8}")
print("-"*80)

for stats in all_stats:
    print(f"{stats['domain']:<30} {stats['total']:<8} {stats['functional']:<8} "
          f"{stats['nonfunctional']:<8} {stats['clear']:<8} {stats['ambiguous']:<8}")

print("-"*80)

# Aggregate stats
total_all = sum(s['total'] for s in all_stats)
fr_all = sum(s['functional'] for s in all_stats)
nfr_all = sum(s['nonfunctional'] for s in all_stats)
clear_all = sum(s['clear'] for s in all_stats)
ambig_all = sum(s['ambiguous'] for s in all_stats)

print(f"{'TOTAL':<30} {total_all:<8} {fr_all:<8} {nfr_all:<8} {clear_all:<8} {ambig_all:<8}")
print()

print(f"Overall Statistics:")
print(f"  Total Requirements Processed: {total_all}")
print(f"  Functional Requirements: {fr_all} ({fr_all/total_all*100:.1f}%)")
print(f"  Non-Functional Requirements: {nfr_all} ({nfr_all/total_all*100:.1f}%)")
print(f"  Clear Requirements: {clear_all} ({clear_all/total_all*100:.1f}%)")
print(f"  Ambiguous Requirements: {ambig_all} ({ambig_all/total_all*100:.1f}%)")
print()

# Most common NFR types across all domains
all_nfr_types = {}
for stats in all_stats:
    for nfr_type, count in stats['nfr_types'].items():
        all_nfr_types[nfr_type] = all_nfr_types.get(nfr_type, 0) + count

print("Most Common NFR Types (Across All Domains):")
for nfr_type, count in sorted(all_nfr_types.items(), key=lambda x: x[1], reverse=True):
    print(f"  • {nfr_type}: {count}")

print()
print("="*80)
print("✅ All BRDs Generated Successfully!")
print("="*80)
print()
print("Generated Files:")
for domain in domains:
    print(f"  • {domain['output']}")
print()
print("Next Steps:")
print("  1. Review generated BRDs in outputs/ folder")
print("  2. Take screenshots for thesis documentation")
print("  3. Launch web app: python app.py")
print()
