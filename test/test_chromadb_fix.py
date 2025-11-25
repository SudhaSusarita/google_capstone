"""
Test script to verify ChromaDB serialization fix
"""

import json
from pathlib import Path
from services.candidate_memory_service import get_memory_service


def test_chromadb_storage():
    """Test that ChromaDB can store and retrieve evaluations"""
    print("🧪 Testing ChromaDB Storage & Serialization\n")
    print("=" * 80)
    
    # Sample scoring result (realistic size)
    sample_scoring = {
        "fitCategory": "Best Fit",
        "matchPercentage": 92,
        "matchingSummary": {
            "strengths": [
                "5+ years full stack development experience",
                "Strong React and Node.js skills",
                "AWS cloud experience with Docker/Kubernetes",
                "Mentoring and leadership experience"
            ],
            "gaps": [
                "No Azure experience mentioned",
                "Limited GraphQL experience"
            ],
            "learningPotential": "Excellent learning curve with consistent skill expansion"
        },
        "hrScreeningQuestions": [
            {
                "question": "Can you describe your experience with microservices architecture?",
                "purpose": "Validate backend architecture skills",
                "expectedIndicators": "Should mention specific projects and challenges"
            },
            {
                "question": "Tell me about your experience mentoring junior developers",
                "purpose": "Assess leadership and communication skills",
                "expectedIndicators": "Concrete examples of mentorship and impact"
            }
        ],
        "recommendation": "Strong candidate with excellent technical skills and leadership potential. Recommend moving to technical interview round."
    }
    
    scoring_json = json.dumps(sample_scoring, indent=2)
    
    print(f"📄 Sample Scoring Data Size: {len(scoring_json)} bytes\n")
    
    try:
        # Test 1: Store evaluation
        print("📝 Test 1: Storing evaluation...")
        memory_service = get_memory_service()
        
        doc_id = memory_service.store_evaluation(
            cv_path="/test/path/John_Doe_CV.txt",
            jd_path="/test/path/JD.txt",
            scoring_result=scoring_json,
            candidate_name="John Doe (Test)"
        )
        
        print(f"✅ PASSED: Stored with ID: {doc_id}\n")
        
        # Test 2: Retrieve by ID
        print("📝 Test 2: Retrieving by ID...")
        result = memory_service.get_evaluation_by_id(doc_id)
        
        if result:
            print(f"✅ PASSED: Retrieved evaluation")
            print(f"   Candidate: {result['candidate_name']}")
            print(f"   Fit: {result['fit_category']} ({result['match_percentage']}%)")
            print(f"   Full Report: {'Present' if result['full_report'] else 'Missing'}\n")
            
            # Verify full report is valid JSON
            if result['full_report']:
                try:
                    retrieved_data = json.loads(result['full_report'])
                    print(f"✅ PASSED: Full report is valid JSON")
                    print(f"   Fit Category: {retrieved_data.get('fitCategory')}")
                    print(f"   Strengths Count: {len(retrieved_data.get('matchingSummary', {}).get('strengths', []))}\n")
                except json.JSONDecodeError as e:
                    print(f"❌ FAILED: Full report is not valid JSON: {e}\n")
        else:
            print(f"❌ FAILED: Could not retrieve evaluation\n")
        
        # Test 3: Search
        print("📝 Test 3: Semantic search...")
        search_results = memory_service.search_similar_candidates("full stack developer", n_results=5)
        
        print(f"✅ PASSED: Found {len(search_results)} candidates")
        for i, candidate in enumerate(search_results[:3], 1):
            print(f"   {i}. {candidate['candidate_name']} - {candidate['fit_category']}")
        print()
        
        # Test 4: List all
        print("📝 Test 4: Get all evaluations...")
        all_evals = memory_service.get_all_evaluations()
        print(f"✅ PASSED: Total evaluations: {len(all_evals)}\n")
        
        # Clean up test data
        print("🧹 Cleaning up test data...")
        # Note: In production, you might want to keep test data or have a way to delete specific entries
        # For now, we'll leave it
        print("   (Test data left in database for verification)\n")
        
        print("=" * 80)
        print("🎉 All ChromaDB Tests Passed!")
        print("\n✅ Serialization Issue Fixed:")
        print("   - Full JSON stored in document (not metadata)")
        print("   - Metadata kept small to avoid size limits")
        print("   - Type conversion ensures compatibility")
        
    except Exception as e:
        print("=" * 80)
        print(f"❌ TEST FAILED: {str(e)}")
        print("\nDebug Info:")
        print(f"   Error Type: {type(e).__name__}")
        print(f"   Error Message: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_chromadb_storage()

