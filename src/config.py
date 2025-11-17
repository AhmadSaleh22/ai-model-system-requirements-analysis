"""
Configuration file for BRD Generator
"""

import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODEL_DIR = os.path.join(BASE_DIR, 'models')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')

# Dataset paths
PROMISE_EXP_PATH = os.path.join(DATA_DIR, 'PROMISE_exp.csv')

# Model paths
BINARY_MODEL_PATH = os.path.join(MODEL_DIR, 'binary_classifier.pkl')
MULTICLASS_MODEL_PATH = os.path.join(MODEL_DIR, 'multiclass_classifier.pkl')
VECTORIZER_PATH = os.path.join(MODEL_DIR, 'tfidf_vectorizer.pkl')

# NFR Categories
NFR_CATEGORIES = [
    'Security',
    'Usability',
    'Performance',
    'Reliability',
    'Maintainability',
    'Portability',
    'Legal',
    'Operability',
    'Availability',
    'Scalability',
    'Fault-tolerance'
]

# Preprocessing parameters
MAX_FEATURES = 5000
NGRAM_RANGE = (1, 2)
TEST_SIZE = 0.2
RANDOM_STATE = 42

# Ambiguity detection keywords
VAGUE_TERMS = [
    'fast', 'slow', 'quick', 'quickly', 'rapidly',
    'easy', 'easily', 'simple', 'simply',
    'user-friendly', 'intuitive',
    'efficient', 'efficiently',
    'robust', 'reliable',
    'scalable', 'flexible',
    'good', 'better', 'best',
    'bad', 'worse', 'worst',
    'high', 'low',
    'adequate', 'sufficient',
    'reasonable', 'appropriate',
    'minimal', 'maximum',
    'optimal', 'optimized'
]

WEAK_MODALS = [
    'should', 'could', 'would',
    'may', 'might', 'possibly',
    'probably', 'perhaps'
]

AMBIGUOUS_PRONOUNS = [
    'it', 'this', 'that', 'these', 'those',
    'they', 'them'
]

# BRD Template settings
BRD_VERSION = "1.0"
BRD_SECTIONS = [
    'Functional Requirements',
    'Non-Functional Requirements',
    'Ambiguous Requirements',
    'Clarification Questions'
]
