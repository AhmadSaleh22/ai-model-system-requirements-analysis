"""
Machine Learning classification models for requirements
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix
)
from imblearn.over_sampling import SMOTE
import joblib
import warnings
warnings.filterwarnings('ignore')

from .preprocessing import RequirementPreprocessor
from . import config


class RequirementClassifier:
    """Binary and multi-class classifier for software requirements"""

    def __init__(self, model_type='svm'):
        """
        Initialize classifier

        Args:
            model_type: Type of model ('svm', 'nb', 'lr', 'rf')
        """
        self.model_type = model_type
        self.preprocessor = RequirementPreprocessor()
        self.vectorizer = TfidfVectorizer(
            max_features=config.MAX_FEATURES,
            ngram_range=config.NGRAM_RANGE
        )

        # Initialize models
        self.models = {
            'svm': LinearSVC(random_state=config.RANDOM_STATE, max_iter=2000),
            'nb': MultinomialNB(),
            'lr': LogisticRegression(random_state=config.RANDOM_STATE, max_iter=1000),
            'rf': RandomForestClassifier(n_estimators=100, random_state=config.RANDOM_STATE)
        }

        self.binary_model = None
        self.multiclass_model = None
        self.is_trained = False

    def train_binary(self, X_train, y_train, X_test=None, y_test=None):
        """
        Train binary classifier (FR vs NFR)

        Args:
            X_train: Training texts
            y_train: Training labels (0=FR, 1=NFR)
            X_test: Test texts (optional)
            y_test: Test labels (optional)

        Returns:
            dict with training metrics
        """
        print(f"Training binary classifier ({self.model_type.upper()})...")

        # Preprocess
        X_train_processed = self.preprocessor.preprocess_batch(X_train)

        # Vectorize
        X_train_vec = self.vectorizer.fit_transform(X_train_processed)

        # Train model
        self.binary_model = self.models[self.model_type]
        self.binary_model.fit(X_train_vec, y_train)

        # Evaluate on training set
        y_train_pred = self.binary_model.predict(X_train_vec)
        train_metrics = {
            'accuracy': accuracy_score(y_train, y_train_pred),
            'precision': precision_score(y_train, y_train_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_train, y_train_pred, average='weighted', zero_division=0),
            'f1': f1_score(y_train, y_train_pred, average='weighted', zero_division=0)
        }

        print(f"Training Accuracy: {train_metrics['accuracy']:.4f}")

        # Evaluate on test set if provided
        test_metrics = {}
        if X_test is not None and y_test is not None:
            X_test_processed = self.preprocessor.preprocess_batch(X_test)
            X_test_vec = self.vectorizer.transform(X_test_processed)
            y_test_pred = self.binary_model.predict(X_test_vec)

            test_metrics = {
                'accuracy': accuracy_score(y_test, y_test_pred),
                'precision': precision_score(y_test, y_test_pred, average='weighted', zero_division=0),
                'recall': recall_score(y_test, y_test_pred, average='weighted', zero_division=0),
                'f1': f1_score(y_test, y_test_pred, average='weighted', zero_division=0)
            }

            print(f"Test Accuracy: {test_metrics['accuracy']:.4f}")
            print(f"\nClassification Report:\n{classification_report(y_test, y_test_pred, target_names=['FR', 'NFR'])}")

        self.is_trained = True
        return {'train': train_metrics, 'test': test_metrics}

    def train_multiclass(self, X_train, y_train, X_test=None, y_test=None, use_smote=True):
        """
        Train multi-class classifier for NFR subtypes

        Args:
            X_train: Training texts (NFRs only)
            y_train: Training labels (NFR types)
            X_test: Test texts (optional)
            y_test: Test labels (optional)
            use_smote: Whether to use SMOTE for class balancing

        Returns:
            dict with training metrics
        """
        print(f"\nTraining multi-class classifier ({self.model_type.upper()})...")

        # Preprocess
        X_train_processed = self.preprocessor.preprocess_batch(X_train)

        # Create new vectorizer for multiclass
        multiclass_vectorizer = TfidfVectorizer(
            max_features=config.MAX_FEATURES,
            ngram_range=config.NGRAM_RANGE
        )
        X_train_vec = multiclass_vectorizer.fit_transform(X_train_processed)

        # Apply SMOTE for class balancing
        if use_smote and len(np.unique(y_train)) > 1:
            print("Applying SMOTE for class balancing...")
            smote = SMOTE(random_state=config.RANDOM_STATE)
            try:
                X_train_vec, y_train = smote.fit_resample(X_train_vec, y_train)
                print(f"After SMOTE: {X_train_vec.shape[0]} samples")
            except Exception as e:
                print(f"SMOTE failed: {e}. Continuing without SMOTE.")

        # Train model
        self.multiclass_model = self.models[self.model_type]
        self.multiclass_model.fit(X_train_vec, y_train)
        self.multiclass_vectorizer = multiclass_vectorizer

        # Evaluate on training set
        y_train_pred = self.multiclass_model.predict(X_train_vec)
        train_metrics = {
            'accuracy': accuracy_score(y_train, y_train_pred),
            'precision': precision_score(y_train, y_train_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_train, y_train_pred, average='weighted', zero_division=0),
            'f1_macro': f1_score(y_train, y_train_pred, average='macro', zero_division=0),
            'f1_micro': f1_score(y_train, y_train_pred, average='micro', zero_division=0)
        }

        print(f"Training Accuracy: {train_metrics['accuracy']:.4f}")

        # Evaluate on test set if provided
        test_metrics = {}
        if X_test is not None and y_test is not None:
            X_test_processed = self.preprocessor.preprocess_batch(X_test)
            X_test_vec = self.multiclass_vectorizer.transform(X_test_processed)
            y_test_pred = self.multiclass_model.predict(X_test_vec)

            test_metrics = {
                'accuracy': accuracy_score(y_test, y_test_pred),
                'precision': precision_score(y_test, y_test_pred, average='weighted', zero_division=0),
                'recall': recall_score(y_test, y_test_pred, average='weighted', zero_division=0),
                'f1_macro': f1_score(y_test, y_test_pred, average='macro', zero_division=0),
                'f1_micro': f1_score(y_test, y_test_pred, average='micro', zero_division=0)
            }

            print(f"Test Accuracy: {test_metrics['accuracy']:.4f}")
            print(f"Test F1 (Macro): {test_metrics['f1_macro']:.4f}")
            print(f"\nClassification Report:\n{classification_report(y_test, y_test_pred)}")

        return {'train': train_metrics, 'test': test_metrics}

    def predict(self, text):
        """
        Predict requirement type

        Args:
            text: Requirement text

        Returns:
            dict with prediction results
        """
        if not self.is_trained:
            raise ValueError("Model not trained yet. Please train the model first.")

        # Preprocess
        text_processed = self.preprocessor.preprocess(text)

        # Vectorize
        text_vec = self.vectorizer.transform([text_processed])

        # Binary prediction
        is_nfr = self.binary_model.predict(text_vec)[0]
        req_type = 'Non-Functional' if is_nfr else 'Functional'

        result = {
            'type': req_type,
            'is_nfr': bool(is_nfr),
            'subtype': None
        }

        # If NFR and multiclass model exists, predict subtype
        if is_nfr and self.multiclass_model is not None:
            text_vec_multi = self.multiclass_vectorizer.transform([text_processed])
            subtype = self.multiclass_model.predict(text_vec_multi)[0]
            result['subtype'] = subtype

        return result

    def predict_batch(self, texts):
        """Predict multiple requirements"""
        return [self.predict(text) for text in texts]

    def save_models(self, binary_path=None, multiclass_path=None, vectorizer_path=None):
        """Save trained models"""
        binary_path = binary_path or config.BINARY_MODEL_PATH
        multiclass_path = multiclass_path or config.MULTICLASS_MODEL_PATH
        vectorizer_path = vectorizer_path or config.VECTORIZER_PATH

        joblib.dump(self.binary_model, binary_path)
        joblib.dump(self.vectorizer, vectorizer_path)

        if self.multiclass_model is not None:
            joblib.dump({
                'model': self.multiclass_model,
                'vectorizer': self.multiclass_vectorizer
            }, multiclass_path)

        print(f"\n✓ Models saved successfully!")

    def load_models(self, binary_path=None, multiclass_path=None, vectorizer_path=None):
        """Load trained models"""
        binary_path = binary_path or config.BINARY_MODEL_PATH
        multiclass_path = multiclass_path or config.MULTICLASS_MODEL_PATH
        vectorizer_path = vectorizer_path or config.VECTORIZER_PATH

        self.binary_model = joblib.load(binary_path)
        self.vectorizer = joblib.load(vectorizer_path)

        try:
            multiclass_data = joblib.load(multiclass_path)
            self.multiclass_model = multiclass_data['model']
            self.multiclass_vectorizer = multiclass_data['vectorizer']
        except:
            print("Warning: Multiclass model not found")

        self.is_trained = True
        print("✓ Models loaded successfully!")


def compare_models(X_train, y_train, X_test, y_test, task='binary'):
    """
    Compare different models

    Args:
        X_train, y_train: Training data
        X_test, y_test: Test data
        task: 'binary' or 'multiclass'

    Returns:
        DataFrame with comparison results
    """
    model_types = ['svm', 'nb', 'lr', 'rf']
    results = []

    for model_type in model_types:
        print(f"\n{'='*60}")
        print(f"Training {model_type.upper()} for {task} classification")
        print('='*60)

        classifier = RequirementClassifier(model_type=model_type)

        if task == 'binary':
            metrics = classifier.train_binary(X_train, y_train, X_test, y_test)
        else:
            metrics = classifier.train_multiclass(X_train, y_train, X_test, y_test)

        results.append({
            'Model': model_type.upper(),
            'Train Acc': f"{metrics['train']['accuracy']:.4f}",
            'Test Acc': f"{metrics['test']['accuracy']:.4f}",
            'Precision': f"{metrics['test']['precision']:.4f}",
            'Recall': f"{metrics['test']['recall']:.4f}",
            'F1': f"{metrics['test'].get('f1', metrics['test'].get('f1_macro', 0)):.4f}"
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    print("Classifier module ready!")
    print("Use train_models.py to train and evaluate models.")
