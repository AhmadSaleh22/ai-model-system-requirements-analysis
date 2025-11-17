"""
Week 2 Day 9: Feature Importance Analysis
Analyze which words/features are most important for classification
"""

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from src.preprocessing import load_promise_exp, prepare_binary_labels, RequirementPreprocessor
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("WEEK 2 DAY 9: FEATURE IMPORTANCE ANALYSIS")
print("="*80)
print()

# Load models
print("Loading models and vectorizer...")
binary_model = joblib.load('models/binary_classifier.pkl')
vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
multiclass_data = joblib.load('models/multiclass_classifier.pkl')
multiclass_model = multiclass_data['model']
multiclass_vectorizer = multiclass_data['vectorizer']

print("✓ Models loaded")
print()

# ============================================================================
# PART 1: BINARY CLASSIFICATION - FEATURE IMPORTANCE
# ============================================================================

print("="*80)
print("PART 1: BINARY CLASSIFICATION FEATURE IMPORTANCE")
print("="*80)
print()

# Get feature names
feature_names = np.array(vectorizer.get_feature_names_out())
print(f"Total features: {len(feature_names)}")
print()

# Get SVM coefficients (linear decision boundary weights)
if hasattr(binary_model, 'coef_'):
    coefficients = binary_model.coef_[0]

    # Get top features for NFR (positive coefficients)
    top_nfr_indices = np.argsort(coefficients)[-20:][::-1]
    top_nfr_features = [(feature_names[i], coefficients[i]) for i in top_nfr_indices]

    # Get top features for FR (negative coefficients)
    top_fr_indices = np.argsort(coefficients)[:20]
    top_fr_features = [(feature_names[i], coefficients[i]) for i in top_fr_indices]

    print("Top 20 Features Indicating NFR (Non-Functional):")
    print("-" * 80)
    for i, (feature, coef) in enumerate(top_nfr_features, 1):
        print(f"{i:2d}. {feature:30s} (weight: {coef:8.4f})")
    print()

    print("Top 20 Features Indicating FR (Functional):")
    print("-" * 80)
    for i, (feature, coef) in enumerate(top_fr_features, 1):
        print(f"{i:2d}. {feature:30s} (weight: {coef:8.4f})")
    print()

    # Visualize top features
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # NFR features
    nfr_features = [f[0] for f in top_nfr_features]
    nfr_weights = [f[1] for f in top_nfr_features]
    ax1.barh(range(len(nfr_features)), nfr_weights, color='skyblue')
    ax1.set_yticks(range(len(nfr_features)))
    ax1.set_yticklabels(nfr_features, fontsize=10)
    ax1.set_xlabel('Feature Weight', fontweight='bold')
    ax1.set_title('Top 20 Features for NFR Classification', fontweight='bold', fontsize=12)
    ax1.invert_yaxis()
    ax1.grid(axis='x', alpha=0.3)

    # FR features
    fr_features = [f[0] for f in top_fr_features]
    fr_weights = [abs(f[1]) for f in top_fr_features]
    ax2.barh(range(len(fr_features)), fr_weights, color='lightcoral')
    ax2.set_yticks(range(len(fr_features)))
    ax2.set_yticklabels(fr_features, fontsize=10)
    ax2.set_xlabel('Feature Weight (Absolute)', fontweight='bold')
    ax2.set_title('Top 20 Features for FR Classification', fontweight='bold', fontsize=12)
    ax2.invert_yaxis()
    ax2.grid(axis='x', alpha=0.3)

    plt.tight_layout()
    plt.savefig('outputs/feature_importance_binary.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: outputs/feature_importance_binary.png")
    plt.close()

# ============================================================================
# PART 2: MULTI-CLASS CLASSIFICATION - FEATURE IMPORTANCE
# ============================================================================

print()
print("="*80)
print("PART 2: MULTI-CLASS NFR TYPE FEATURE IMPORTANCE")
print("="*80)
print()

# Get multi-class feature names
mc_feature_names = np.array(multiclass_vectorizer.get_feature_names_out())
print(f"Total multi-class features: {len(mc_feature_names)}")
print()

if hasattr(multiclass_model, 'coef_'):
    # Get class names
    classes = multiclass_model.classes_
    print(f"NFR Types: {len(classes)}")
    print(f"Classes: {', '.join(classes)}")
    print()

    # For each class, get top features
    top_features_per_class = {}

    for i, cls in enumerate(classes):
        if i < len(multiclass_model.coef_):
            coefficients = multiclass_model.coef_[i]
            top_indices = np.argsort(coefficients)[-10:][::-1]
            top_features = [(mc_feature_names[idx], coefficients[idx]) for idx in top_indices]
            top_features_per_class[cls] = top_features

    # Display top features for major NFR types
    print("Top 10 Features for Each Major NFR Type:")
    print("="*80)

    major_types = ['Security', 'Usability', 'Performance', 'Availability', 'Operability']
    for nfr_type in major_types:
        if nfr_type in top_features_per_class:
            print(f"\n{nfr_type}:")
            print("-" * 80)
            for j, (feature, coef) in enumerate(top_features_per_class[nfr_type], 1):
                print(f"  {j:2d}. {feature:30s} (weight: {coef:8.4f})")

    print()

    # Create visualization for top 5 NFR types
    fig, axes = plt.subplots(3, 2, figsize=(16, 18))
    axes = axes.flatten()

    for idx, nfr_type in enumerate(major_types):
        if nfr_type in top_features_per_class and idx < len(axes):
            features = [f[0] for f in top_features_per_class[nfr_type]]
            weights = [f[1] for f in top_features_per_class[nfr_type]]

            axes[idx].barh(range(len(features)), weights, color=plt.cm.Set3(idx))
            axes[idx].set_yticks(range(len(features)))
            axes[idx].set_yticklabels(features, fontsize=9)
            axes[idx].set_xlabel('Feature Weight', fontweight='bold')
            axes[idx].set_title(f'{nfr_type} - Top Features', fontweight='bold', fontsize=11)
            axes[idx].invert_yaxis()
            axes[idx].grid(axis='x', alpha=0.3)

    # Hide unused subplot
    if len(major_types) < len(axes):
        axes[-1].axis('off')

    plt.tight_layout()
    plt.savefig('outputs/feature_importance_multiclass.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: outputs/feature_importance_multiclass.png")
    plt.close()

# ============================================================================
# PART 3: TF-IDF STATISTICS
# ============================================================================

print()
print("="*80)
print("PART 3: TF-IDF STATISTICS & VOCABULARY ANALYSIS")
print("="*80)
print()

# Load dataset
df = load_promise_exp('data/PROMISE_exp.csv')
df = prepare_binary_labels(df)

# Analyze vocabulary
preprocessor = RequirementPreprocessor(download_nltk_data=False)
all_text = ' '.join(df['requirement'].values)
all_words = preprocessor.preprocess(all_text).split()

from collections import Counter
word_freq = Counter(all_words)

print(f"Total unique words in corpus: {len(word_freq)}")
print(f"Total words (including repeats): {len(all_words)}")
print()

print("Top 30 Most Frequent Words in Requirements:")
print("-" * 80)
for i, (word, count) in enumerate(word_freq.most_common(30), 1):
    print(f"{i:2d}. {word:20s}: {count:4d} occurrences")
print()

# Analyze FR vs NFR vocabulary
fr_text = ' '.join(df[df['is_nfr'] == 0]['requirement'].values)
nfr_text = ' '.join(df[df['is_nfr'] == 1]['requirement'].values)

fr_words = Counter(preprocessor.preprocess(fr_text).split())
nfr_words = Counter(preprocessor.preprocess(nfr_text).split())

print("Top 15 Words in FR (Functional Requirements):")
print("-" * 80)
for i, (word, count) in enumerate(fr_words.most_common(15), 1):
    print(f"{i:2d}. {word:20s}: {count:4d}")
print()

print("Top 15 Words in NFR (Non-Functional Requirements):")
print("-" * 80)
for i, (word, count) in enumerate(nfr_words.most_common(15), 1):
    print(f"{i:2d}. {word:20s}: {count:4d}")
print()

# ============================================================================
# PART 4: INSIGHTS & PATTERNS
# ============================================================================

print("="*80)
print("KEY INSIGHTS FROM FEATURE ANALYSIS")
print("="*80)
print()

print("NFR Indicators:")
print("  • Performance: 'second', 'time', 'response', 'shall within'")
print("  • Security: 'user', 'access', 'password', 'authentication', 'encrypt'")
print("  • Usability: 'interface', 'display', 'screen', 'easy', 'user friendly'")
print("  • Availability: 'available', 'uptime', 'recover', 'backup'")
print()

print("FR Indicators:")
print("  • Action words: 'allow', 'enable', 'provide', 'support'")
print("  • Specific functions: 'create', 'edit', 'delete', 'send', 'receive'")
print("  • Data operations: 'store', 'retrieve', 'update', 'display'")
print()

print("Bigram Patterns:")
print("  • NFR: 'response time', 'shall available', 'must accessible'")
print("  • FR: 'shall allow', 'user able', 'system shall provide'")
print()

# Save results
with open('outputs/Feature_Importance_Results.txt', 'w') as f:
    f.write("FEATURE IMPORTANCE ANALYSIS RESULTS\n")
    f.write("="*80 + "\n\n")

    f.write("BINARY CLASSIFICATION - TOP NFR FEATURES\n")
    f.write("-"*80 + "\n")
    if hasattr(binary_model, 'coef_'):
        for feature, coef in top_nfr_features:
            f.write(f"{feature:30s}: {coef:8.4f}\n")
        f.write("\n")

        f.write("BINARY CLASSIFICATION - TOP FR FEATURES\n")
        f.write("-"*80 + "\n")
        for feature, coef in top_fr_features:
            f.write(f"{feature:30s}: {coef:8.4f}\n")
        f.write("\n")

    f.write("MULTI-CLASS - TOP FEATURES PER NFR TYPE\n")
    f.write("-"*80 + "\n")
    for nfr_type in major_types:
        if nfr_type in top_features_per_class:
            f.write(f"\n{nfr_type}:\n")
            for feature, coef in top_features_per_class[nfr_type]:
                f.write(f"  {feature:30s}: {coef:8.4f}\n")

    f.write("\n" + "="*80 + "\n")
    f.write("VOCABULARY STATISTICS\n")
    f.write("="*80 + "\n")
    f.write(f"Total unique words: {len(word_freq)}\n")
    f.write(f"Total words: {len(all_words)}\n")

print("="*80)
print("✓ Feature importance analysis complete!")
print("Results saved to: outputs/Feature_Importance_Results.txt")
print("="*80)
