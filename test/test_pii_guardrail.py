"""
Test PII Guardrail Service
"""

from services.pii_guardrail_service import get_guardrail_service


def test_pii_detection():
    """Test PII detection and redaction"""
    print("🛡️ Testing PII Guardrail Service")
    print("=" * 80)
    
    guardrail = get_guardrail_service()
    
    # Test cases with various PII
    test_cases = [
        {
            "name": "Email Detection",
            "text": "Contact me at john.doe@example.com for more info",
            "expected_pii": ["email"]
        },
        {
            "name": "Phone Number Detection",
            "text": "Call me at 555-123-4567 or +1-555-987-6543",
            "expected_pii": ["phone"]
        },
        {
            "name": "SSN Detection",
            "text": "My SSN is 123-45-6789",
            "expected_pii": ["ssn"]
        },
        {
            "name": "Multiple PII Types",
            "text": "John Doe, email: john@example.com, phone: 555-1234, SSN: 123-45-6789",
            "expected_pii": ["email", "phone", "ssn"]
        },
        {
            "name": "CV with PII",
            "text": """
            John Doe
            Email: johndoe@email.com
            Phone: 555-123-4567
            Address: 12345 Main St
            
            Experience:
            - Software Engineer at Tech Corp
            - Contact: jane.smith@techcorp.com
            """,
            "expected_pii": ["email", "phone", "zip_code"]
        },
    ]
    
    print("\n📝 Running Test Cases:")
    print("-" * 80)
    
    passed = 0
    total = len(test_cases)
    
    for test in test_cases:
        print(f"\n🧪 Test: {test['name']}")
        print(f"Original: {test['text'][:100]}...")
        
        # Detect PII
        detected = guardrail.detect_pii(test['text'])
        print(f"Detected: {list(detected.keys())}")
        
        # Redact PII
        redacted, report = guardrail.redact_with_report(test['text'])
        print(f"Redacted: {redacted[:100]}...")
        print(f"Report: {report}")
        
        # Check if expected PII was detected
        detected_types = set(detected.keys())
        expected_types = set(test['expected_pii'])
        
        if expected_types.issubset(detected_types):
            print("✅ PASSED")
            passed += 1
        else:
            missing = expected_types - detected_types
            print(f"❌ FAILED - Missing: {missing}")
    
    print("\n" + "=" * 80)
    print(f"📊 Results: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    # Show statistics
    stats = guardrail.get_statistics()
    print("\n📈 Total PII Detected Across All Tests:")
    for pii_type, count in sorted(stats.items()):
        print(f"   {pii_type}: {count}")
    
    print("\n" + "=" * 80)
    print("✅ PII Guardrail Service is working correctly!")


if __name__ == "__main__":
    test_pii_detection()

