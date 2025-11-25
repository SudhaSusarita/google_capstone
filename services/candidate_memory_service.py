"""
Candidate Memory Service using ChromaDB
Stores and retrieves candidate evaluations for semantic search and historical queries
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.config import Settings


class CandidateMemoryService:
    """Persistent storage and semantic search for candidate evaluations"""
    
    def __init__(self, persist_directory: str = None):
        """
        Initialize ChromaDB client
        
        Args:
            persist_directory: Where to store the database (default: capstone/storage/chroma_db)
        """
        if persist_directory is None:
            persist_directory = str(Path(__file__).parent.parent / "storage" / "chroma_db")
        
        # Create directory if it doesn't exist
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB with persistent storage
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection for candidate evaluations
        self.collection = self.client.get_or_create_collection(
            name="candidate_evaluations",
            metadata={"description": "HR candidate evaluation results"}
        )
    
    def store_evaluation(
        self, 
        cv_path: str, 
        jd_path: str, 
        scoring_result: str,
        candidate_name: str = None
    ) -> str:
        """
        Store a candidate evaluation in ChromaDB
        
        Args:
            cv_path: Path to CV file
            jd_path: Path to JD file
            scoring_result: JSON string containing the full scoring report
            candidate_name: Optional candidate name for easier reference
            
        Returns:
            Document ID of stored evaluation
        """
        try:
            # Parse the scoring result to extract key information
            scoring_data = json.loads(scoring_result)
            
            # Extract candidate name from CV path if not provided
            if candidate_name is None:
                candidate_name = Path(cv_path).stem
            
            # Create a unique document ID
            doc_id = f"{candidate_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Create searchable text from scoring data (includes full JSON for retrieval)
            searchable_text = f"""
            Candidate: {candidate_name}
            Fit Category: {scoring_data.get('fitCategory', 'Unknown')}
            Match Percentage: {scoring_data.get('matchPercentage', 0)}%
            
            Strengths: {', '.join(scoring_data.get('matchingSummary', {}).get('strengths', []))}
            Gaps: {', '.join(scoring_data.get('matchingSummary', {}).get('gaps', []))}
            Learning Potential: {scoring_data.get('matchingSummary', {}).get('learningPotential', '')}
            
            Recommendation: {scoring_data.get('recommendation', '')}
            
            === FULL SCORING DATA (JSON) ===
            {scoring_result}
            """
            
            # Store in ChromaDB - Keep metadata simple to avoid size limits
            self.collection.add(
                documents=[searchable_text],
                metadatas=[{
                    "candidate_name": str(candidate_name),
                    "cv_path": str(cv_path),
                    "jd_path": str(jd_path),
                    "fit_category": str(scoring_data.get('fitCategory', 'Unknown')),
                    "match_percentage": float(scoring_data.get('matchPercentage', 0)),
                    "timestamp": datetime.now().isoformat()
                }],
                ids=[doc_id]
            )
            
            return doc_id
            
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON in scoring_result: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to store evaluation: {str(e)}")
    
    def search_similar_candidates(
        self, 
        query: str, 
        n_results: int = 5,
        fit_category_filter: str = None
    ) -> list[dict]:
        """
        Search for similar candidates using semantic search
        
        Args:
            query: Natural language query (e.g., "Python developers with cloud experience")
            n_results: Number of results to return
            fit_category_filter: Optional filter by fit category
            
        Returns:
            List of matching candidate evaluations
        """
        try:
            # Build filter if specified
            where_filter = None
            if fit_category_filter:
                where_filter = {"fit_category": fit_category_filter}
            
            # Perform semantic search
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter,
                include=["documents", "metadatas"]
            )
            
            # Format results
            candidates = []
            if results['ids'] and len(results['ids'][0]) > 0:
                for i, doc_id in enumerate(results['ids'][0]):
                    metadata = results['metadatas'][0][i]
                    document = results['documents'][0][i] if results.get('documents') else ""
                    
                    # Extract full JSON from document if present
                    full_report = self._extract_json_from_document(document)
                    
                    candidates.append({
                        "id": doc_id,
                        "candidate_name": metadata.get("candidate_name"),
                        "fit_category": metadata.get("fit_category"),
                        "match_percentage": metadata.get("match_percentage"),
                        "timestamp": metadata.get("timestamp"),
                        "full_report": full_report
                    })
            
            return candidates
            
        except Exception as e:
            raise Exception(f"Search failed: {str(e)}")
    
    def _extract_json_from_document(self, document: str) -> str:
        """Extract the JSON scoring data from the document text"""
        try:
            # Find the JSON section
            if "=== FULL SCORING DATA (JSON) ===" in document:
                parts = document.split("=== FULL SCORING DATA (JSON) ===")
                if len(parts) > 1:
                    return parts[1].strip()
            return ""
        except Exception:
            return ""
    
    def get_evaluation_by_id(self, doc_id: str) -> Optional[dict]:
        """
        Retrieve a specific evaluation by ID
        
        Args:
            doc_id: Document ID
            
        Returns:
            Evaluation data or None if not found
        """
        try:
            result = self.collection.get(
                ids=[doc_id],
                include=["documents", "metadatas"]
            )
            
            if result['ids'] and len(result['ids']) > 0:
                metadata = result['metadatas'][0]
                document = result['documents'][0] if result.get('documents') else ""
                
                # Extract full JSON from document
                full_report = self._extract_json_from_document(document)
                
                return {
                    "id": doc_id,
                    "candidate_name": metadata.get("candidate_name"),
                    "cv_path": metadata.get("cv_path"),
                    "jd_path": metadata.get("jd_path"),
                    "fit_category": metadata.get("fit_category"),
                    "match_percentage": metadata.get("match_percentage"),
                    "timestamp": metadata.get("timestamp"),
                    "full_report": full_report
                }
            return None
            
        except Exception as e:
            raise Exception(f"Failed to retrieve evaluation: {str(e)}")
    
    def get_all_evaluations(self, limit: int = 100) -> list[dict]:
        """
        Get all stored evaluations
        
        Args:
            limit: Maximum number of evaluations to return
            
        Returns:
            List of all evaluations
        """
        try:
            result = self.collection.get(limit=limit)
            
            evaluations = []
            if result['ids']:
                for i, doc_id in enumerate(result['ids']):
                    metadata = result['metadatas'][i]
                    evaluations.append({
                        "id": doc_id,
                        "candidate_name": metadata.get("candidate_name"),
                        "fit_category": metadata.get("fit_category"),
                        "match_percentage": metadata.get("match_percentage"),
                        "timestamp": metadata.get("timestamp")
                    })
            
            return evaluations
            
        except Exception as e:
            raise Exception(f"Failed to retrieve evaluations: {str(e)}")
    
    def count_evaluations(self) -> int:
        """Get total number of stored evaluations"""
        return self.collection.count()
    
    def clear_all(self):
        """Clear all stored evaluations (use with caution!)"""
        self.client.delete_collection("candidate_evaluations")
        self.collection = self.client.get_or_create_collection(
            name="candidate_evaluations",
            metadata={"description": "HR candidate evaluation results"}
        )


# Singleton instance
_memory_service: Optional[CandidateMemoryService] = None


def get_memory_service() -> CandidateMemoryService:
    """Get or create the singleton CandidateMemoryService instance"""
    global _memory_service
    if _memory_service is None:
        _memory_service = CandidateMemoryService()
    return _memory_service

