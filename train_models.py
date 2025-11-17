"""
Training script for BRD Generator models
"""

import os
import pandas as pd
from sklearn.model_selection import train_test_split
from src import config
from src.preprocessing import (
    load_promise_exp,
    prepare_binary_labels,
    prepare_multiclass_labels
)
from src.classifier import RequirementClassifier, compare_models


def train_all_models():
    """Train binary and multi-class classification models"""

    print("=" * 80)
    print("AI-DRIVEN BRD GENERATOR - MODEL TRAINING")
    print("=" * 80)
    print()

    # Create models directory if it doesn't exist
    os.makedirs(config.MODEL_DIR, exist_ok=True)

    # Load dataset
    print("Step 1: Loading PROMISE_exp dataset...")
    print("-" * 80)

    if not os.path.exists(config.PROMISE_EXP_PATH):
        print(f"✗ Dataset not found at: {config.PROMISE_EXP_PATH}")
        print("\nPlease run: python download_dataset.py")
        return

    df = load_promise_exp(config.PROMISE_EXP_PATH)
    if df is None:
        print("✗ Failed to load dataset")
        return

    print(f"✓ Loaded {len(df)} requirements")
    print()

    # Prepare binary labels
    print("Step 2: Preparing binary classification data (FR vs NFR)...")
    print("-" * 80)

    df = prepare_binary_labels(df)
    print(f"✓ Binary labels prepared")
    print(f"  Functional: {(df['is_nfr'] == 0).sum()}")
    print(f"  Non-Functional: {(df['is_nfr'] == 1).sum()}")
    print()

    # Get requirement column name
    text_column = 'RequirementText' if 'RequirementText' in df.columns else 'requirement'

    # Split data for binary classification
    X = df[text_column]
    y_binary = df['is_nfr']

    X_train_bin, X_test_bin, y_train_bin, y_test_bin = train_test_split(
        X, y_binary,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=y_binary
    )

    print(f"Training set: {len(X_train_bin)} samples")
    print(f"Test set: {len(X_test_bin)} samples")
    print()

    # Train binary classifier
    print("Step 3: Training Binary Classifier...")
    print("-" * 80)

    binary_classifier = RequirementClassifier(model_type='svm')
    binary_metrics = binary_classifier.train_binary(
        X_train_bin, y_train_bin,
        X_test_bin, y_test_bin
    )

    # Save binary model
    binary_classifier.save_models()
    print()

    # Prepare multi-class data (NFRs only)
    print("Step 4: Preparing multi-class classification data (NFR subtypes)...")
    print("-" * 80)

    nfr_df = prepare_multiclass_labels(df)

    if nfr_df.empty:
        print("✗ No NFR data available for multi-class training")
        return

    print(f"✓ NFR data prepared: {len(nfr_df)} samples")
    print("\nNFR type distribution:")
    print(nfr_df['nfr_type'].value_counts())
    print()

    # Split NFR data
    X_nfr = nfr_df[text_column]
    y_nfr = nfr_df['nfr_type']

    # Check if we have enough samples for each class
    min_class_count = y_nfr.value_counts().min()
    if min_class_count < 2:
        print(f"⚠️  Warning: Some classes have only {min_class_count} sample(s)")
        print("Filtering out classes with < 2 samples...")
        valid_classes = y_nfr.value_counts()[y_nfr.value_counts() >= 2].index
        mask = y_nfr.isin(valid_classes)
        X_nfr = X_nfr[mask]
        y_nfr = y_nfr[mask]
        print(f"Remaining samples: {len(X_nfr)}")
        print()

    X_train_nfr, X_test_nfr, y_train_nfr, y_test_nfr = train_test_split(
        X_nfr, y_nfr,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=y_nfr
    )

    print(f"NFR Training set: {len(X_train_nfr)} samples")
    print(f"NFR Test set: {len(X_test_nfr)} samples")
    print()

    # Train multi-class classifier
    print("Step 5: Training Multi-Class Classifier...")
    print("-" * 80)

    multiclass_classifier = RequirementClassifier(model_type='svm')
    multiclass_classifier.vectorizer = binary_classifier.vectorizer  # Reuse binary vectorizer for consistency

    multiclass_metrics = multiclass_classifier.train_multiclass(
        X_train_nfr, y_train_nfr,
        X_test_nfr, y_test_nfr,
        use_smote=True
    )

    # Save multi-class model separately
    import joblib
    joblib.dump({
        'model': multiclass_classifier.multiclass_model,
        'vectorizer': multiclass_classifier.multiclass_vectorizer
    }, config.MULTICLASS_MODEL_PATH)

    print()

    # Summary
    print("=" * 80)
    print("TRAINING COMPLETE!")
    print("=" * 80)
    print()
    print("Binary Classification Results:")
    print(f"  Test Accuracy: {binary_metrics['test']['accuracy']:.4f}")
    print(f"  Test F1-Score: {binary_metrics['test']['f1']:.4f}")
    print()
    print("Multi-Class Classification Results:")
    print(f"  Test Accuracy: {multiclass_metrics['test']['accuracy']:.4f}")
    print(f"  Test F1-Score (Macro): {multiclass_metrics['test']['f1_macro']:.4f}")
    print()
    print("Models saved to:")
    print(f"  - {config.BINARY_MODEL_PATH}")
    print(f"  - {config.MULTICLASS_MODEL_PATH}")
    print(f"  - {config.VECTORIZER_PATH}")
    print()
    print("Next step: Run 'python app.py' to launch the web interface!")
    print("=" * 80)


def compare_all_models():
    """Compare different ML algorithms"""

    print("=" * 80)
    print("COMPARING DIFFERENT ML ALGORITHMS")
    print("=" * 80)
    print()

    # Load dataset
    df = load_promise_exp(config.PROMISE_EXP_PATH)
    if df is None:
        return

    df = prepare_binary_labels(df)

    text_column = 'RequirementText' if 'RequirementText' in df.columns else 'requirement'
    X = df[text_column]
    y_binary = df['is_nfr']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_binary,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=y_binary
    )

    # Compare models
    print("BINARY CLASSIFICATION COMPARISON")
    print("=" * 80)
    results_df = compare_models(X_train, y_train, X_test, y_test, task='binary')
    print("\nResults:")
    print(results_df.to_string(index=False))
    print()

    # Multi-class comparison
    nfr_df = prepare_multiclass_labels(df)
    if not nfr_df.empty:
        X_nfr = nfr_df[text_column]
        y_nfr = nfr_df['nfr_type']

        # Filter classes
        valid_classes = y_nfr.value_counts()[y_nfr.value_counts() >= 2].index
        mask = y_nfr.isin(valid_classes)
        X_nfr = X_nfr[mask]
        y_nfr = y_nfr[mask]

        X_train_nfr, X_test_nfr, y_train_nfr, y_test_nfr = train_test_split(
            X_nfr, y_nfr,
            test_size=config.TEST_SIZE,
            random_state=config.RANDOM_STATE,
            stratify=y_nfr
        )

        print("\nMULTI-CLASS CLASSIFICATION COMPARISON")
        print("=" * 80)
        results_nfr_df = compare_models(X_train_nfr, y_train_nfr, X_test_nfr, y_test_nfr, task='multiclass')
        print("\nResults:")
        print(results_nfr_df.to_string(index=False))


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--compare":
        compare_all_models()
    else:
        train_all_models()
