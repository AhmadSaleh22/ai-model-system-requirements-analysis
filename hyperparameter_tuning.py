"""
Week 2 Day 10-11: Hyperparameter Tuning & Ensemble Methods
Optimize model parameters and test ensemble approaches
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.svm import SVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from src.preprocessing import load_promise_exp, prepare_binary_labels, RequirementPreprocessor
from imblearn.over_sampling import SMOTE
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("WEEK 2 DAY 10-11: HYPERPARAMETER TUNING & ENSEMBLE METHODS")
print("="*80)
print()

# Load data
print("Loading dataset...")
df = load_promise_exp('data/PROMISE_exp.csv')
df = prepare_binary_labels(df)

# Prepare splits
train_df, test_df = train_test_split(df, test_size=0.2, random_state=42, stratify=df['is_nfr'])

# Preprocess
preprocessor = RequirementPreprocessor(download_nltk_data=False)
X_train_processed = preprocessor.preprocess_batch(train_df['requirement'].values)
X_test_processed = preprocessor.preprocess_batch(test_df['requirement'].values)

y_train = train_df['is_nfr'].values
y_test = test_df['is_nfr'].values

# Load vectorizer
vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
X_train_vec = vectorizer.transform(X_train_processed)
X_test_vec = vectorizer.transform(X_test_processed)

# Apply SMOTE
smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train_vec, y_train)

print(f"Training samples: {X_train_balanced.shape[0]}")
print(f"Test samples: {X_test_vec.shape[0]}")
print()

# ============================================================================
# PART 1: HYPERPARAMETER TUNING FOR SVM
# ============================================================================

print("="*80)
print("PART 1: SVM HYPERPARAMETER TUNING")
print("="*80)
print()

print("Testing different C and kernel parameters...")
print("This may take a few minutes...")
print()

param_grid_svm = {
    'C': [0.1, 1, 10],
    'kernel': ['linear', 'rbf'],
    'gamma': ['scale', 'auto']
}

svm = SVC(random_state=42)
grid_search_svm = GridSearchCV(svm, param_grid_svm, cv=3, scoring='accuracy', n_jobs=-1, verbose=1)
grid_search_svm.fit(X_train_balanced, y_train_balanced)

print("Best SVM Parameters:")
print(grid_search_svm.best_params_)
print(f"Best CV Score: {grid_search_svm.best_score_:.4f}")
print()

# Evaluate best SVM
best_svm = grid_search_svm.best_estimator_
y_pred_svm = best_svm.predict(X_test_vec)
svm_metrics = {
    'accuracy': accuracy_score(y_test, y_pred_svm),
    'precision': precision_score(y_test, y_pred_svm, average='weighted'),
    'recall': recall_score(y_test, y_pred_svm, average='weighted'),
    'f1': f1_score(y_test, y_pred_svm, average='weighted')
}

print("Optimized SVM Performance:")
print(f"  Accuracy:  {svm_metrics['accuracy']:.4f}")
print(f"  Precision: {svm_metrics['precision']:.4f}")
print(f"  Recall:    {svm_metrics['recall']:.4f}")
print(f"  F1-Score:  {svm_metrics['f1']:.4f}")
print()

# ============================================================================
# PART 2: HYPERPARAMETER TUNING FOR LOGISTIC REGRESSION
# ============================================================================

print("="*80)
print("PART 2: LOGISTIC REGRESSION HYPERPARAMETER TUNING")
print("="*80)
print()

param_grid_lr = {
    'C': [0.01, 0.1, 1, 10, 100],
    'penalty': ['l2'],
    'solver': ['lbfgs', 'saga'],
    'max_iter': [1000]
}

lr = LogisticRegression(random_state=42)
grid_search_lr = GridSearchCV(lr, param_grid_lr, cv=3, scoring='accuracy', n_jobs=-1, verbose=1)
grid_search_lr.fit(X_train_balanced, y_train_balanced)

print("Best Logistic Regression Parameters:")
print(grid_search_lr.best_params_)
print(f"Best CV Score: {grid_search_lr.best_score_:.4f}")
print()

# Evaluate best LR
best_lr = grid_search_lr.best_estimator_
y_pred_lr = best_lr.predict(X_test_vec)
lr_metrics = {
    'accuracy': accuracy_score(y_test, y_pred_lr),
    'precision': precision_score(y_test, y_pred_lr, average='weighted'),
    'recall': recall_score(y_test, y_pred_lr, average='weighted'),
    'f1': f1_score(y_test, y_pred_lr, average='weighted')
}

print("Optimized Logistic Regression Performance:")
print(f"  Accuracy:  {lr_metrics['accuracy']:.4f}")
print(f"  Precision: {lr_metrics['precision']:.4f}")
print(f"  Recall:    {lr_metrics['recall']:.4f}")
print(f"  F1-Score:  {lr_metrics['f1']:.4f}")
print()

# ============================================================================
# PART 3: ENSEMBLE METHODS
# ============================================================================

print("="*80)
print("PART 3: ENSEMBLE METHODS")
print("="*80)
print()

# Create individual classifiers
svm_ens = SVC(kernel='rbf', C=1, probability=True, random_state=42)
nb_ens = MultinomialNB()
lr_ens = LogisticRegression(C=1, max_iter=1000, random_state=42)
rf_ens = RandomForestClassifier(n_estimators=100, random_state=42)

# Train individual models
print("Training individual models for ensemble...")
svm_ens.fit(X_train_balanced, y_train_balanced)
nb_ens.fit(X_train_balanced, y_train_balanced)
lr_ens.fit(X_train_balanced, y_train_balanced)
rf_ens.fit(X_train_balanced, y_train_balanced)
print("✓ Individual models trained")
print()

# Hard Voting Ensemble
print("Testing Hard Voting Ensemble...")
voting_hard = VotingClassifier(
    estimators=[('svm', svm_ens), ('nb', nb_ens), ('lr', lr_ens)],
    voting='hard'
)
voting_hard.fit(X_train_balanced, y_train_balanced)
y_pred_hard = voting_hard.predict(X_test_vec)

hard_metrics = {
    'accuracy': accuracy_score(y_test, y_pred_hard),
    'precision': precision_score(y_test, y_pred_hard, average='weighted'),
    'recall': recall_score(y_test, y_pred_hard, average='weighted'),
    'f1': f1_score(y_test, y_pred_hard, average='weighted')
}

print("Hard Voting Ensemble Performance:")
print(f"  Accuracy:  {hard_metrics['accuracy']:.4f}")
print(f"  Precision: {hard_metrics['precision']:.4f}")
print(f"  Recall:    {hard_metrics['recall']:.4f}")
print(f"  F1-Score:  {hard_metrics['f1']:.4f}")
print()

# Soft Voting Ensemble
print("Testing Soft Voting Ensemble...")
voting_soft = VotingClassifier(
    estimators=[('svm', svm_ens), ('nb', nb_ens), ('lr', lr_ens)],
    voting='soft'
)
voting_soft.fit(X_train_balanced, y_train_balanced)
y_pred_soft = voting_soft.predict(X_test_vec)

soft_metrics = {
    'accuracy': accuracy_score(y_test, y_pred_soft),
    'precision': precision_score(y_test, y_pred_soft, average='weighted'),
    'recall': recall_score(y_test, y_pred_soft, average='weighted'),
    'f1': f1_score(y_test, y_pred_soft, average='weighted')
}

print("Soft Voting Ensemble Performance:")
print(f"  Accuracy:  {soft_metrics['accuracy']:.4f}")
print(f"  Precision: {soft_metrics['precision']:.4f}")
print(f"  Recall:    {soft_metrics['recall']:.4f}")
print(f"  F1-Score:  {soft_metrics['f1']:.4f}")
print()

# ============================================================================
# PART 4: RESULTS COMPARISON
# ============================================================================

print("="*80)
print("COMPREHENSIVE RESULTS COMPARISON")
print("="*80)
print()

# Load original model for comparison
original_svm = joblib.load('models/binary_classifier.pkl')
y_pred_original = original_svm.predict(X_test_vec)
original_metrics = {
    'accuracy': accuracy_score(y_test, y_pred_original),
    'precision': precision_score(y_test, y_pred_original, average='weighted'),
    'recall': recall_score(y_test, y_pred_original, average='weighted'),
    'f1': f1_score(y_test, y_pred_original, average='weighted')
}

results_df = pd.DataFrame({
    'Model': ['Original SVM', 'Optimized SVM', 'Optimized LR', 'Hard Voting', 'Soft Voting'],
    'Accuracy': [
        original_metrics['accuracy'],
        svm_metrics['accuracy'],
        lr_metrics['accuracy'],
        hard_metrics['accuracy'],
        soft_metrics['accuracy']
    ],
    'Precision': [
        original_metrics['precision'],
        svm_metrics['precision'],
        lr_metrics['precision'],
        hard_metrics['precision'],
        soft_metrics['precision']
    ],
    'Recall': [
        original_metrics['recall'],
        svm_metrics['recall'],
        lr_metrics['recall'],
        hard_metrics['recall'],
        soft_metrics['recall']
    ],
    'F1-Score': [
        original_metrics['f1'],
        svm_metrics['f1'],
        lr_metrics['f1'],
        hard_metrics['f1'],
        soft_metrics['f1']
    ]
})

print(results_df.to_string(index=False))
print()

# Find best model
best_idx = results_df['Accuracy'].idxmax()
best_model_name = results_df.loc[best_idx, 'Model']
best_accuracy = results_df.loc[best_idx, 'Accuracy']

print(f"🏆 Best Model: {best_model_name}")
print(f"   Accuracy: {best_accuracy:.4f} ({best_accuracy*100:.2f}%)")
print()

# Calculate improvements
improvement_over_original = ((best_accuracy - original_metrics['accuracy']) / original_metrics['accuracy']) * 100

if improvement_over_original > 0:
    print(f"✓ Improvement over original: +{improvement_over_original:.2f}%")
elif improvement_over_original < 0:
    print(f"⚠️  Performance change: {improvement_over_original:.2f}%")
else:
    print("   Same as original performance")
print()

# ============================================================================
# PART 5: RECOMMENDATIONS
# ============================================================================

print("="*80)
print("RECOMMENDATIONS & INSIGHTS")
print("="*80)
print()

print("Key Findings:")
if svm_metrics['accuracy'] >= original_metrics['accuracy']:
    print("  ✓ Hyperparameter tuning improved or maintained SVM performance")
else:
    print("  • Original SVM parameters were already near-optimal")

if hard_metrics['accuracy'] > original_metrics['accuracy'] or soft_metrics['accuracy'] > original_metrics['accuracy']:
    print("  ✓ Ensemble methods show promise for further improvement")
else:
    print("  • Single SVM model performs as well as ensembles")

print()
print("Recommendations:")
print("  1. Use optimized hyperparameters for production deployment")
print("  2. Consider ensemble methods if interpretability is not critical")
print("  3. Monitor performance with additional real-world data")
print("  4. Regular retraining as dataset grows")
print()

# Save results
with open('outputs/Hyperparameter_Tuning_Results.txt', 'w') as f:
    f.write("HYPERPARAMETER TUNING & ENSEMBLE RESULTS\n")
    f.write("="*80 + "\n\n")

    f.write("BEST SVM PARAMETERS:\n")
    f.write(str(grid_search_svm.best_params_) + "\n\n")

    f.write("BEST LOGISTIC REGRESSION PARAMETERS:\n")
    f.write(str(grid_search_lr.best_params_) + "\n\n")

    f.write("COMPREHENSIVE RESULTS:\n")
    f.write(results_df.to_string(index=False) + "\n\n")

    f.write(f"BEST MODEL: {best_model_name}\n")
    f.write(f"BEST ACCURACY: {best_accuracy:.4f}\n")

print("="*80)
print("✓ Hyperparameter tuning complete!")
print("Results saved to: outputs/Hyperparameter_Tuning_Results.txt")
print("="*80)
