"""
Week 2 Day 8: Error Analysis & Confusion Matrices
Detailed analysis of model predictions and misclassifications
"""

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report
from src.preprocessing import load_promise_exp, prepare_binary_labels, prepare_multiclass_labels
from src.config import NFR_CATEGORIES
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("WEEK 2 DAY 8: ERROR ANALYSIS & CONFUSION MATRICES")
print("="*80)
print()

# Load test data
print("Loading dataset and models...")
df = load_promise_exp('data/PROMISE_exp.csv')
df = prepare_binary_labels(df)

# Split data (same as training)
from sklearn.model_selection import train_test_split
train_df, test_df = train_test_split(df, test_size=0.2, random_state=42, stratify=df['is_nfr'])

# Reset index to ensure proper column access
train_df = train_df.reset_index(drop=True)
test_df = test_df.reset_index(drop=True)

# Debug: print columns
print(f"DataFrame columns: {test_df.columns.tolist()}")
print(f"First row: {test_df.iloc[0].to_dict()}")
print()

# Load models
binary_model = joblib.load('models/binary_classifier.pkl')
vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
multiclass_data = joblib.load('models/multiclass_classifier.pkl')
multiclass_model = multiclass_data['model']
multiclass_vectorizer = multiclass_data['vectorizer']

# Load preprocessor
from src.preprocessing import RequirementPreprocessor
preprocessor = RequirementPreprocessor(download_nltk_data=False)

print(f"✓ Loaded {len(test_df)} test samples")
print()

# ============================================================================
# PART 1: BINARY CLASSIFICATION CONFUSION MATRIX
# ============================================================================

print("="*80)
print("PART 1: BINARY CLASSIFICATION ANALYSIS")
print("="*80)
print()

# Preprocess and predict
X_test = test_df['requirement'].values
y_test = test_df['is_nfr'].values

X_test_processed = preprocessor.preprocess_batch(X_test)
X_test_vec = vectorizer.transform(X_test_processed)
y_pred = binary_model.predict(X_test_vec)

# Confusion Matrix
cm_binary = confusion_matrix(y_test, y_pred)
print("Confusion Matrix (Binary):")
print(f"                Predicted")
print(f"                FR    NFR")
print(f"Actual FR    {cm_binary[0,0]:4d}  {cm_binary[0,1]:4d}")
print(f"       NFR   {cm_binary[1,0]:4d}  {cm_binary[1,1]:4d}")
print()

# Calculate metrics from confusion matrix
tn, fp, fn, tp = cm_binary.ravel()
accuracy = (tp + tn) / (tp + tn + fp + fn)
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

print(f"True Negatives (FR→FR):  {tn}")
print(f"False Positives (FR→NFR): {fp}")
print(f"False Negatives (NFR→FR): {fn}")
print(f"True Positives (NFR→NFR): {tp}")
print()
print(f"Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"Precision: {precision:.4f} ({precision*100:.2f}%)")
print(f"Recall:    {recall:.4f} ({recall*100:.2f}%)")
print(f"F1-Score:  {f1:.4f} ({f1*100:.2f}%)")
print()

# Visualize confusion matrix
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(cm_binary, annot=True, fmt='d', cmap='Blues',
            xticklabels=['FR', 'NFR'],
            yticklabels=['FR', 'NFR'],
            cbar_kws={'label': 'Count'},
            annot_kws={'size': 16})
ax.set_xlabel('Predicted Label', fontsize=12, fontweight='bold')
ax.set_ylabel('True Label', fontsize=12, fontweight='bold')
ax.set_title('Binary Classification Confusion Matrix', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('outputs/confusion_matrix_binary.png', dpi=300, bbox_inches='tight')
print("✓ Saved: outputs/confusion_matrix_binary.png")
plt.close()

# ============================================================================
# PART 2: MISCLASSIFICATION ANALYSIS
# ============================================================================

print()
print("="*80)
print("PART 2: MISCLASSIFICATION ANALYSIS")
print("="*80)
print()

# Find misclassified samples
misclassified_mask = y_test != y_pred
misclassified_df = test_df[misclassified_mask].copy()
misclassified_df['predicted'] = y_pred[misclassified_mask]

print(f"Total Misclassifications: {len(misclassified_df)} / {len(test_df)} ({len(misclassified_df)/len(test_df)*100:.1f}%)")
print()

# Type 1 Error: FR predicted as NFR
type1_errors = misclassified_df[misclassified_df['is_nfr'] == 0]
print(f"Type 1 Errors (FR → NFR): {len(type1_errors)}")

# Type 2 Error: NFR predicted as FR
type2_errors = misclassified_df[misclassified_df['is_nfr'] == 1]
print(f"Type 2 Errors (NFR → FR): {len(type2_errors)}")
print()

# Analyze Type 1 Errors (False Positives)
print("-" * 80)
print("TYPE 1 ERRORS - Functional Requirements Misclassified as NFR:")
print("-" * 80)
if len(type1_errors) > 0:
    print(f"\nShowing first 5 of {len(type1_errors)} errors:\n")
    for idx, (_, row) in enumerate(type1_errors.head(5).iterrows(), 1):
        print(f"{idx}. \"{row['requirement']}\"")
        print()
else:
    print("No Type 1 errors found!")
print()

# Analyze Type 2 Errors (False Negatives)
print("-" * 80)
print("TYPE 2 ERRORS - Non-Functional Requirements Misclassified as FR:")
print("-" * 80)
if len(type2_errors) > 0:
    print(f"\nShowing first 5 of {len(type2_errors)} errors:\n")
    for idx, (_, row) in enumerate(type2_errors.head(5).iterrows(), 1):
        print(f"{idx}. \"{row['requirement']}\"")
        print()
else:
    print("No Type 2 errors found!")
print()

# ============================================================================
# PART 3: MULTI-CLASS CONFUSION MATRIX (NFR Types)
# ============================================================================

print("="*80)
print("PART 3: MULTI-CLASS NFR CLASSIFICATION ANALYSIS")
print("="*80)
print()

# Filter only NFR samples
nfr_test_df = test_df[test_df['is_nfr'] == 1].copy()
print(f"Analyzing {len(nfr_test_df)} NFR samples...")
print()

if len(nfr_test_df) > 0:
    # Prepare multi-class labels
    nfr_test_df = prepare_multiclass_labels(nfr_test_df)

    X_nfr_test = nfr_test_df['requirement'].values
    y_nfr_test = nfr_test_df['label'].values

    # Predict
    X_nfr_processed = preprocessor.preprocess_batch(X_nfr_test)
    X_nfr_vec = multiclass_vectorizer.transform(X_nfr_processed)
    y_nfr_pred = multiclass_model.predict(X_nfr_vec)

    # Get unique classes present in test set
    unique_classes = sorted(set(y_nfr_test) | set(y_nfr_pred))

    # Confusion Matrix
    cm_multiclass = confusion_matrix(y_nfr_test, y_nfr_pred, labels=unique_classes)

    print(f"Classes in test set: {len(unique_classes)}")
    print(f"Classes: {', '.join(unique_classes)}")
    print()

    # Visualize multi-class confusion matrix
    fig, ax = plt.subplots(figsize=(14, 12))
    sns.heatmap(cm_multiclass, annot=True, fmt='d', cmap='YlOrRd',
                xticklabels=unique_classes,
                yticklabels=unique_classes,
                cbar_kws={'label': 'Count'},
                annot_kws={'size': 10})
    ax.set_xlabel('Predicted NFR Type', fontsize=12, fontweight='bold')
    ax.set_ylabel('True NFR Type', fontsize=12, fontweight='bold')
    ax.set_title('Multi-Class NFR Classification Confusion Matrix', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig('outputs/confusion_matrix_multiclass.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: outputs/confusion_matrix_multiclass.png")
    plt.close()

    # Per-class accuracy
    print()
    print("Per-Class Performance:")
    print("-" * 80)

    class_accuracies = []
    for i, cls in enumerate(unique_classes):
        mask = y_nfr_test == cls
        if mask.sum() > 0:
            cls_accuracy = (y_nfr_test[mask] == y_nfr_pred[mask]).sum() / mask.sum()
            cls_count = mask.sum()
            class_accuracies.append({
                'class': cls,
                'accuracy': cls_accuracy,
                'count': cls_count
            })
            print(f"{cls:20s}: {cls_accuracy:.4f} ({cls_accuracy*100:.1f}%) - {cls_count} samples")

    print()

    # Identify most confused pairs
    print("Most Common Misclassifications:")
    print("-" * 80)

    misclass_pairs = []
    for i, true_cls in enumerate(unique_classes):
        for j, pred_cls in enumerate(unique_classes):
            if i != j and cm_multiclass[i, j] > 0:
                misclass_pairs.append({
                    'true': true_cls,
                    'predicted': pred_cls,
                    'count': cm_multiclass[i, j]
                })

    misclass_pairs = sorted(misclass_pairs, key=lambda x: x['count'], reverse=True)

    if misclass_pairs:
        for pair in misclass_pairs[:10]:  # Top 10
            print(f"{pair['true']:15s} → {pair['predicted']:15s}: {pair['count']} errors")
    else:
        print("No misclassifications found!")

    print()

# ============================================================================
# PART 4: ERROR PATTERNS ANALYSIS
# ============================================================================

print()
print("="*80)
print("PART 4: ERROR PATTERN ANALYSIS")
print("="*80)
print()

# Analyze text length of misclassified vs correctly classified
correct_mask = ~misclassified_mask
correct_df = test_df[correct_mask].copy()

correct_lengths = [len(str(text).split()) for text in correct_df['requirement']]
misclass_lengths = [len(str(text).split()) for text in misclassified_df['requirement']]

print("Text Length Analysis:")
print("-" * 80)
print(f"Correctly Classified:")
print(f"  Average length: {np.mean(correct_lengths):.1f} words")
print(f"  Min: {np.min(correct_lengths)}, Max: {np.max(correct_lengths)}")
print()
print(f"Misclassified:")
print(f"  Average length: {np.mean(misclass_lengths):.1f} words")
print(f"  Min: {np.min(misclass_lengths)}, Max: {np.max(misclass_lengths)}")
print()

# Common words in misclassifications
print("Common Keywords in Misclassifications:")
print("-" * 80)

from collections import Counter
import re

all_words_misclass = []
for text in misclassified_df['requirement']:
    words = re.findall(r'\b\w+\b', str(text).lower())
    all_words_misclass.extend([w for w in words if len(w) > 3])

word_counts = Counter(all_words_misclass)
print("Top 20 words in misclassified requirements:")
for word, count in word_counts.most_common(20):
    print(f"  {word:15s}: {count}")
print()

# ============================================================================
# PART 5: SUMMARY & INSIGHTS
# ============================================================================

print("="*80)
print("KEY FINDINGS & INSIGHTS")
print("="*80)
print()

print("Binary Classification:")
print(f"  ✓ Overall Accuracy: {accuracy*100:.2f}%")
print(f"  ✓ Error Rate: {(1-accuracy)*100:.2f}%")
print(f"  • Type 1 Errors (FR→NFR): {fp} ({fp/len(test_df)*100:.1f}%)")
print(f"  • Type 2 Errors (NFR→FR): {fn} ({fn/len(test_df)*100:.1f}%)")
print()

if len(nfr_test_df) > 0:
    overall_nfr_acc = (y_nfr_test == y_nfr_pred).sum() / len(y_nfr_test)
    print("Multi-Class NFR Classification:")
    print(f"  ✓ Overall Accuracy: {overall_nfr_acc*100:.2f}%")
    print(f"  • Number of NFR types: {len(unique_classes)}")

    if class_accuracies:
        best_class = max(class_accuracies, key=lambda x: x['accuracy'])
        worst_class = min(class_accuracies, key=lambda x: x['accuracy'])
        print(f"  • Best performing: {best_class['class']} ({best_class['accuracy']*100:.1f}%)")
        print(f"  • Worst performing: {worst_class['class']} ({worst_class['accuracy']*100:.1f}%)")
print()

print("Error Patterns:")
if np.mean(misclass_lengths) > np.mean(correct_lengths) * 1.2:
    print("  ⚠️  Longer requirements tend to be misclassified more often")
elif np.mean(misclass_lengths) < np.mean(correct_lengths) * 0.8:
    print("  ⚠️  Shorter requirements tend to be misclassified more often")
else:
    print("  ✓ Text length does not significantly affect classification accuracy")
print()

print("Recommendations:")
print("  1. Review Type 1 and Type 2 errors to identify improvement areas")
print("  2. Consider augmenting training data for poorly performing NFR types")
print("  3. Analyze common keywords in misclassifications for feature engineering")
print("  4. Investigate confused NFR type pairs for refinement")
print()

# Save detailed results
with open('outputs/Error_Analysis_Results.txt', 'w') as f:
    f.write("ERROR ANALYSIS & CONFUSION MATRIX RESULTS\n")
    f.write("="*80 + "\n\n")

    f.write("BINARY CLASSIFICATION\n")
    f.write("-"*80 + "\n")
    f.write(f"Accuracy: {accuracy:.4f}\n")
    f.write(f"Precision: {precision:.4f}\n")
    f.write(f"Recall: {recall:.4f}\n")
    f.write(f"F1-Score: {f1:.4f}\n\n")

    f.write("Confusion Matrix:\n")
    f.write(f"TN={tn}, FP={fp}, FN={fn}, TP={tp}\n\n")

    f.write(f"Type 1 Errors: {len(type1_errors)}\n")
    f.write(f"Type 2 Errors: {len(type2_errors)}\n\n")

    if len(nfr_test_df) > 0:
        f.write("MULTI-CLASS NFR CLASSIFICATION\n")
        f.write("-"*80 + "\n")
        f.write(f"Overall Accuracy: {overall_nfr_acc:.4f}\n\n")

        f.write("Per-Class Accuracy:\n")
        for ca in class_accuracies:
            f.write(f"  {ca['class']:20s}: {ca['accuracy']:.4f} ({ca['count']} samples)\n")
        f.write("\n")

        f.write("Most Confused Pairs:\n")
        for pair in misclass_pairs[:10]:
            f.write(f"  {pair['true']:15s} → {pair['predicted']:15s}: {pair['count']}\n")

print("="*80)
print("✓ Error analysis complete!")
print("Results saved to: outputs/Error_Analysis_Results.txt")
print("="*80)
