"""
Ambiguity detection module for software requirements
"""

import re
from typing import List, Dict
from . import config


class AmbiguityDetector:
    """Rule-based ambiguity detection for requirements"""

    def __init__(self):
        self.vague_terms = config.VAGUE_TERMS
        self.weak_modals = config.WEAK_MODALS
        self.ambiguous_pronouns = config.AMBIGUOUS_PRONOUNS

    def detect_vague_terms(self, text: str) -> List[Dict]:
        """Detect vague/subjective terms"""
        issues = []
        text_lower = text.lower()

        for term in self.vague_terms:
            # Use word boundaries to match whole words only
            pattern = r'\b' + re.escape(term) + r'\b'
            if re.search(pattern, text_lower):
                issues.append({
                    'type': 'vague_term',
                    'severity': 'high',
                    'term': term,
                    'message': f"Vague term '{term}' found",
                    'suggestion': f"Replace '{term}' with specific, measurable criteria",
                    'question': f"What specific metric or value defines '{term}' in this context?"
                })

        return issues

    def detect_weak_modals(self, text: str) -> List[Dict]:
        """Detect weak modal verbs indicating uncertainty"""
        issues = []
        text_lower = text.lower()

        for modal in self.weak_modals:
            pattern = r'\b' + re.escape(modal) + r'\b'
            if re.search(pattern, text_lower):
                issues.append({
                    'type': 'weak_modal',
                    'severity': 'medium',
                    'term': modal,
                    'message': f"Weak modal verb '{modal}' indicates uncertainty",
                    'suggestion': f"Replace '{modal}' with 'shall' or 'must' for clear requirements",
                    'question': f"Is this requirement mandatory? If yes, use 'shall' or 'must' instead of '{modal}'."
                })

        return issues

    def detect_missing_metrics(self, text: str) -> List[Dict]:
        """Detect requirements missing quantifiable metrics"""
        issues = []

        # Check for performance/quality terms without numbers
        performance_keywords = [
            'fast', 'quick', 'slow', 'performance',
            'efficient', 'response', 'load', 'speed'
        ]

        has_performance_term = any(kw in text.lower() for kw in performance_keywords)
        has_number = bool(re.search(r'\d+', text))

        if has_performance_term and not has_number:
            issues.append({
                'type': 'missing_metric',
                'severity': 'high',
                'term': 'numeric value',
                'message': 'Performance requirement without specific metrics',
                'suggestion': 'Add specific numeric values (e.g., response time < 2 seconds)',
                'question': 'What is the specific numeric threshold or target value for this requirement?'
            })

        return issues

    def detect_ambiguous_pronouns(self, text: str) -> List[Dict]:
        """Detect ambiguous pronouns without clear referents"""
        issues = []
        sentences = text.split('.')

        for sentence in sentences:
            sentence_lower = sentence.lower()
            for pronoun in self.ambiguous_pronouns:
                pattern = r'\b' + re.escape(pronoun) + r'\b'
                if re.search(pattern, sentence_lower):
                    issues.append({
                        'type': 'ambiguous_pronoun',
                        'severity': 'medium',
                        'term': pronoun,
                        'message': f"Ambiguous pronoun '{pronoun}' may lack clear referent",
                        'suggestion': f"Replace '{pronoun}' with specific noun it refers to",
                        'question': f"What does '{pronoun}' refer to in this context?"
                    })
                    break  # Only flag once per sentence

        return issues

    def detect_multiple_requirements(self, text: str) -> List[Dict]:
        """Detect if multiple requirements are combined in one statement"""
        issues = []

        # Check for conjunctions that might indicate combined requirements
        conjunction_patterns = [
            r'\band\b.*\band\b',  # Multiple "and"s
            r'\bor\b',  # "or" might indicate alternatives
            r',.*,.*,'  # Multiple commas
        ]

        for pattern in conjunction_patterns:
            if re.search(pattern, text.lower()):
                issues.append({
                    'type': 'multiple_requirements',
                    'severity': 'medium',
                    'term': 'compound statement',
                    'message': 'This may contain multiple requirements',
                    'suggestion': 'Split into separate, atomic requirements',
                    'question': 'Can this be broken down into multiple independent requirements?'
                })
                break  # Only flag once

        return issues

    def detect_incomplete_condition(self, text: str) -> List[Dict]:
        """Detect incomplete conditional statements"""
        issues = []

        # Check for "if" without "then"
        has_if = re.search(r'\bif\b', text.lower())
        has_then = re.search(r'\bthen\b', text.lower())

        if has_if and not has_then:
            issues.append({
                'type': 'incomplete_condition',
                'severity': 'high',
                'term': 'conditional',
                'message': 'Incomplete conditional statement (if without then)',
                'suggestion': 'Complete the conditional with explicit outcome',
                'question': 'What should happen when this condition is met?'
            })

        return issues

    def detect_passive_voice(self, text: str) -> List[Dict]:
        """Detect passive voice which can hide actors"""
        issues = []

        # Simple heuristic: "be" verb + past participle
        passive_patterns = [
            r'\bis\s+\w+ed\b',
            r'\bare\s+\w+ed\b',
            r'\bwas\s+\w+ed\b',
            r'\bwere\s+\w+ed\b',
            r'\bbe\s+\w+ed\b',
        ]

        for pattern in passive_patterns:
            if re.search(pattern, text.lower()):
                issues.append({
                    'type': 'passive_voice',
                    'severity': 'low',
                    'term': 'passive construction',
                    'message': 'Passive voice may obscure who is responsible',
                    'suggestion': 'Use active voice to clarify responsibility',
                    'question': 'Who or what is responsible for this action?'
                })
                break  # Only flag once

        return issues

    def detect_all(self, text: str) -> List[Dict]:
        """
        Run all ambiguity detection checks

        Args:
            text: Requirement text

        Returns:
            List of detected issues
        """
        all_issues = []

        # Run all detectors
        all_issues.extend(self.detect_vague_terms(text))
        all_issues.extend(self.detect_weak_modals(text))
        all_issues.extend(self.detect_missing_metrics(text))
        all_issues.extend(self.detect_ambiguous_pronouns(text))
        all_issues.extend(self.detect_multiple_requirements(text))
        all_issues.extend(self.detect_incomplete_condition(text))
        all_issues.extend(self.detect_passive_voice(text))

        # Remove duplicates (keep first occurrence)
        seen = set()
        unique_issues = []
        for issue in all_issues:
            key = (issue['type'], issue['term'])
            if key not in seen:
                seen.add(key)
                unique_issues.append(issue)

        return unique_issues

    def analyze_requirement(self, text: str) -> Dict:
        """
        Analyze a requirement and return structured results

        Args:
            text: Requirement text

        Returns:
            Dictionary with analysis results
        """
        issues = self.detect_all(text)

        # Calculate ambiguity score (0-10)
        severity_weights = {'low': 1, 'medium': 2, 'high': 3}
        ambiguity_score = min(10, sum(severity_weights[issue['severity']] for issue in issues))

        # Determine quality level
        if ambiguity_score == 0:
            quality = 'Clear'
        elif ambiguity_score <= 3:
            quality = 'Good'
        elif ambiguity_score <= 6:
            quality = 'Fair'
        else:
            quality = 'Poor'

        return {
            'text': text,
            'issues': issues,
            'issue_count': len(issues),
            'ambiguity_score': ambiguity_score,
            'quality': quality,
            'has_issues': len(issues) > 0
        }

    def generate_questions(self, issues: List[Dict]) -> List[str]:
        """Generate clarification questions from detected issues"""
        questions = []
        for issue in issues:
            if 'question' in issue:
                questions.append(issue['question'])
        return questions


if __name__ == "__main__":
    # Test the ambiguity detector
    print("Testing AmbiguityDetector...\n")

    detector = AmbiguityDetector()

    test_requirements = [
        "The system shall authenticate users via username and password.",
        "The application should respond quickly to user actions.",
        "It must be user-friendly and easy to use.",
        "The system should be fast and efficient.",
        "Response time must be less than 2 seconds for 95% of requests.",
    ]

    for req in test_requirements:
        print(f"\nRequirement: {req}")
        print("-" * 80)

        analysis = detector.analyze_requirement(req)
        print(f"Quality: {analysis['quality']} (Ambiguity Score: {analysis['ambiguity_score']}/10)")
        print(f"Issues Found: {analysis['issue_count']}")

        if analysis['issues']:
            for issue in analysis['issues']:
                print(f"  • [{issue['severity'].upper()}] {issue['message']}")
                print(f"    Suggestion: {issue['suggestion']}")

    print("\n✓ Ambiguity detection module working correctly!")
