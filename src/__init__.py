"""
AI-Driven BRD Generator Package
"""

__version__ = "1.0.0"
__author__ = "Sahab AlHumaed"

from . import config
from .preprocessing import RequirementPreprocessor
from .classifier import RequirementClassifier
from .ambiguity import AmbiguityDetector
from .brd_generator import BRDGenerator

__all__ = [
    'config',
    'RequirementPreprocessor',
    'RequirementClassifier',
    'AmbiguityDetector',
    'BRDGenerator'
]
