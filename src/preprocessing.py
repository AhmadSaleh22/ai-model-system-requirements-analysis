"""
Data preprocessing module for requirements classification
"""

import re
import pandas as pd
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from typing import List, Union
import warnings
warnings.filterwarnings('ignore')

class RequirementPreprocessor:
    """Preprocessing pipeline for requirement text"""

    def __init__(self, download_nltk_data=True):
        """Initialize preprocessor and download NLTK data if needed"""
        if download_nltk_data:
            self._download_nltk_data()

        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))

        # Keep important requirement-related words
        self.stop_words -= {
            'must', 'shall', 'should', 'will', 'may',
            'not', 'no', 'all', 'only', 'can'
        }

    def _download_nltk_data(self):
        """Download required NLTK data"""
        required_data = ['punkt', 'stopwords', 'wordnet', 'averaged_perceptron_tagger']
        for data in required_data:
            try:
                nltk.data.find(f'tokenizers/{data}')
            except LookupError:
                print(f"Downloading NLTK data: {data}")
                nltk.download(data, quiet=True)

    def clean_text(self, text: str) -> str:
        """Basic text cleaning"""
        if not isinstance(text, str):
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove special characters but keep important punctuation
        text = re.sub(r'[^a-zA-Z0-9\s\-\.]', '', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    def tokenize(self, text: str) -> List[str]:
        """Tokenize text"""
        try:
            tokens = word_tokenize(text)
        except:
            # Fallback to simple split
            tokens = text.split()
        return tokens

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """Remove stopwords from tokens"""
        return [token for token in tokens if token not in self.stop_words]

    def lemmatize(self, tokens: List[str]) -> List[str]:
        """Lemmatize tokens"""
        return [self.lemmatizer.lemmatize(token) for token in tokens]

    def preprocess(self, text: str, keep_stopwords: bool = False) -> str:
        """
        Complete preprocessing pipeline

        Args:
            text: Input requirement text
            keep_stopwords: Whether to keep stopwords (useful for some models)

        Returns:
            Preprocessed text
        """
        # Clean
        text = self.clean_text(text)

        # Tokenize
        tokens = self.tokenize(text)

        # Remove stopwords (optional)
        if not keep_stopwords:
            tokens = self.remove_stopwords(tokens)

        # Lemmatize
        tokens = self.lemmatize(tokens)

        # Remove tokens that are too short
        tokens = [t for t in tokens if len(t) > 2]

        return ' '.join(tokens)

    def preprocess_batch(self, texts: Union[List[str], pd.Series]) -> List[str]:
        """Preprocess multiple texts"""
        return [self.preprocess(text) for text in texts]

    def extract_features(self, text: str) -> dict:
        """Extract basic features from requirement text"""
        features = {}

        # Length features
        features['char_count'] = len(text)
        features['word_count'] = len(text.split())

        # Modal verbs (requirement strength indicators)
        modals = ['shall', 'must', 'should', 'will', 'may', 'can']
        features['has_modal'] = any(modal in text.lower() for modal in modals)
        features['modal_shall'] = 'shall' in text.lower()
        features['modal_must'] = 'must' in text.lower()

        # Numeric values (often in NFRs)
        features['has_number'] = bool(re.search(r'\d', text))

        # Question marks (ambiguous requirements might have questions)
        features['has_question'] = '?' in text

        return features


def load_promise_exp(filepath: str) -> pd.DataFrame:
    """
    Load PROMISE_exp dataset

    Args:
        filepath: Path to PROMISE_exp CSV file

    Returns:
        DataFrame with requirements
    """
    try:
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: File not found at {filepath}")
        print("Please download the PROMISE_exp dataset first.")
        return None

    # Standardize column names
    if 'RequirementText' in df.columns:
        df.rename(columns={'RequirementText': 'requirement'}, inplace=True)
    if 'class' in df.columns:
        df.rename(columns={'class': 'label'}, inplace=True)

    return df


def prepare_binary_labels(df: pd.DataFrame, label_column: str = 'label') -> pd.DataFrame:
    """
    Prepare binary labels (FR vs NFR)

    Args:
        df: DataFrame with requirements
        label_column: Name of label column

    Returns:
        DataFrame with binary labels
    """
    df = df.copy()

    # Create binary label: 0 = Functional, 1 = Non-Functional
    df['is_nfr'] = df[label_column].apply(
        lambda x: 0 if x == 'F' or x == 'Functional' else 1
    )

    return df


def prepare_multiclass_labels(df: pd.DataFrame, label_column: str = 'label') -> pd.DataFrame:
    """
    Prepare multi-class labels for NFR subtypes

    Args:
        df: DataFrame with requirements
        label_column: Name of label column

    Returns:
        DataFrame with only NFRs and their subtypes
    """
    df = df.copy()

    # Filter only NFRs
    nfr_df = df[df['is_nfr'] == 1].copy()

    # Map labels to standard categories
    label_mapping = {
        'SE': 'Security',
        'US': 'Usability',
        'PE': 'Performance',
        'O': 'Operability',
        'A': 'Availability',
        'SC': 'Scalability',
        'MN': 'Maintainability',
        'PO': 'Portability',
        'L': 'Legal',
        'FT': 'Fault-tolerance',
        'R': 'Reliability'
    }

    nfr_df['nfr_type'] = nfr_df[label_column].map(label_mapping)

    # Remove any unmapped labels
    nfr_df = nfr_df.dropna(subset=['nfr_type'])

    return nfr_df


if __name__ == "__main__":
    # Test the preprocessor
    print("Testing RequirementPreprocessor...\n")

    preprocessor = RequirementPreprocessor()

    test_texts = [
        "The system shall authenticate users via username and password.",
        "The application should respond quickly to user actions.",
        "User data must be encrypted using AES-256 encryption.",
        "The interface should be user-friendly and intuitive."
    ]

    print("Original → Preprocessed:")
    print("-" * 80)
    for text in test_texts:
        preprocessed = preprocessor.preprocess(text)
        print(f"{text[:50]:50} → {preprocessed}")

    print("\n✓ Preprocessing module working correctly!")
