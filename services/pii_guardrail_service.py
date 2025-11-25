"""
PII Guardrail Service - Detect and redact Personally Identifiable Information
"""

import re
from typing import Dict, List


class PIIGuardrailService:
    """Service to detect and redact PII from text"""
    
    # Regex patterns for common PII
    PATTERNS = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone': r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
        'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
        'credit_card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        'zip_code': r'\b\d{5}(?:-\d{4})?\b',
        'ip_address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        'date_of_birth': r'\b(?:0?[1-9]|1[0-2])[/-](?:0?[1-9]|[12]\d|3[01])[/-](?:19|20)\d{2}\b',
    }
    
    REPLACEMENTS = {
        'email': '[EMAIL]',
        'phone': '[PHONE]',
        'ssn': '[SSN]',
        'credit_card': '[CREDIT_CARD]',
        'zip_code': '[ZIP]',
        'ip_address': '[IP]',
        'date_of_birth': '[DOB]',
    }
    
    def __init__(self, enable_logging: bool = True):
        """
        Initialize PII Guardrail Service
        
        Args:
            enable_logging: Whether to log detected PII types
        """
        self.enable_logging = enable_logging
        self.detection_counts: Dict[str, int] = {}
    
    def detect_pii(self, text: str) -> Dict[str, List[str]]:
        """
        Detect PII in text without redacting
        
        Args:
            text: Text to scan for PII
            
        Returns:
            Dictionary mapping PII type to list of detected values
        """
        detected = {}
        
        for pii_type, pattern in self.PATTERNS.items():
            matches = re.findall(pattern, text)
            if matches:
                # Handle tuple matches (like phone numbers with groups)
                if matches and isinstance(matches[0], tuple):
                    matches = ['-'.join(m) for m in matches]
                detected[pii_type] = matches
                
                # Update counts
                count = len(matches)
                self.detection_counts[pii_type] = self.detection_counts.get(pii_type, 0) + count
        
        return detected
    
    def redact_pii(self, text: str, pii_types: List[str] = None) -> str:
        """
        Redact PII from text
        
        Args:
            text: Text to redact PII from
            pii_types: Specific PII types to redact (None = all types)
            
        Returns:
            Text with PII redacted
        """
        redacted_text = text
        types_to_redact = pii_types or list(self.PATTERNS.keys())
        
        for pii_type in types_to_redact:
            if pii_type in self.PATTERNS:
                pattern = self.PATTERNS[pii_type]
                replacement = self.REPLACEMENTS[pii_type]
                redacted_text = re.sub(pattern, replacement, redacted_text)
        
        return redacted_text
    
    def redact_with_report(self, text: str) -> tuple[str, Dict[str, int]]:
        """
        Redact PII and return a report of what was redacted
        
        Args:
            text: Text to redact PII from
            
        Returns:
            Tuple of (redacted_text, report)
            report: Dictionary mapping PII type to count of redactions
        """
        detected = self.detect_pii(text)
        redacted = self.redact_pii(text)
        
        report = {pii_type: len(values) for pii_type, values in detected.items()}
        
        if self.enable_logging and report:
            print(f"🛡️ PII Guardrail: Redacted {sum(report.values())} PII instances")
            for pii_type, count in report.items():
                print(f"   - {pii_type}: {count}")
        
        return redacted, report
    
    def get_statistics(self) -> Dict[str, int]:
        """Get total PII detection statistics"""
        return self.detection_counts.copy()
    
    def reset_statistics(self):
        """Reset PII detection statistics"""
        self.detection_counts.clear()


# Singleton instance
_guardrail_service = None


def get_guardrail_service() -> PIIGuardrailService:
    """Get or create the singleton PIIGuardrailService instance"""
    global _guardrail_service
    if _guardrail_service is None:
        _guardrail_service = PIIGuardrailService()
    return _guardrail_service


def redact_pii_from_text(text: str) -> str:
    """
    Convenience function to redact PII from text
    
    Args:
        text: Text to redact
        
    Returns:
        Text with PII redacted
    """
    service = get_guardrail_service()
    return service.redact_pii(text)

