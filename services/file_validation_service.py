"""
File Validation Service for CV and JD documents
Can be used as an MCP tool or standalone service
"""

from pathlib import Path
from datetime import datetime
from pydantic import BaseModel


class FileValidationResult(BaseModel):
    """Result of file validation"""
    is_valid: bool
    file_type: str  # 'cv' or 'jd'
    error_message: str | None = None
    saved_path: str | None = None


def validate_and_save_file(file_path: str, expected_type: str) -> FileValidationResult:
    """
    Validate if file is proper CV or JD format and save to storage.
    
    This service can be exposed as an MCP tool for reusability across agents.
    
    Args:
        file_path: Path to the file to validate
        expected_type: 'cv' or 'jd'
    
    Returns:
        FileValidationResult with validation status and saved path
    
    Validation checks:
    - File exists
    - Is .txt format
    - Not empty
    - Minimum 100 characters
    - Contains expected keywords for CV or JD
    """
    try:
        path = Path(file_path)
        
        # Check if file exists
        if not path.exists():
            return FileValidationResult(
                is_valid=False,
                file_type=expected_type,
                error_message=f"File not found: {file_path}"
            )
        
        # Check if it's a .txt file
        if path.suffix.lower() != '.txt':
            return FileValidationResult(
                is_valid=False,
                file_type=expected_type,
                error_message=f"File must be .txt format, got: {path.suffix}"
            )
        
        # Read file content
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        
        # Check if empty
        if not content:
            return FileValidationResult(
                is_valid=False,
                file_type=expected_type,
                error_message="File is empty"
            )
        
        # Check minimum length (at least 100 characters for meaningful CV/JD)
        if len(content) < 100:
            return FileValidationResult(
                is_valid=False,
                file_type=expected_type,
                error_message=f"File too short ({len(content)} chars). Need at least 100 characters for valid {expected_type.upper()}"
            )
        
        # Basic content validation based on type
        content_lower = content.lower()
        
        if expected_type == 'cv':
            # CV should contain typical CV keywords
            cv_keywords = ['experience', 'skills', 'education', 'work', 'project', 'role', 'position']
            matches = sum(1 for keyword in cv_keywords if keyword in content_lower)
            
            if matches < 2:
                return FileValidationResult(
                    is_valid=False,
                    file_type=expected_type,
                    error_message=f"File doesn't look like a CV. Expected keywords like: {', '.join(cv_keywords)}"
                )
        
        elif expected_type == 'jd':
            # JD should contain typical job description keywords
            jd_keywords = ['responsibilities', 'requirements', 'qualifications', 'skills', 'experience', 'role', 'position', 'job']
            matches = sum(1 for keyword in jd_keywords if keyword in content_lower)
            
            if matches < 2:
                return FileValidationResult(
                    is_valid=False,
                    file_type=expected_type,
                    error_message=f"File doesn't look like a JD. Expected keywords like: {', '.join(jd_keywords)}"
                )
        
        # Save to storage folder with timestamp
        # Get storage path relative to the mcp folder
        storage_dir = Path(__file__).parent.parent / "storage"
        storage_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_filename = f"{expected_type.upper()}_{timestamp}.txt"
        saved_path = storage_dir / new_filename
        
        # Copy file to storage
        with open(saved_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return FileValidationResult(
            is_valid=True,
            file_type=expected_type,
            saved_path=str(saved_path)
        )
    
    except Exception as e:
        return FileValidationResult(
            is_valid=False,
            file_type=expected_type,
            error_message=f"Error processing file: {str(e)}"
        )


# MCP Tool wrapper (if needed for MCP server integration)
def validate_cv(file_path: str) -> FileValidationResult:
    """MCP tool: Validate CV file"""
    return validate_and_save_file(file_path, 'cv')


def validate_jd(file_path: str) -> FileValidationResult:
    """MCP tool: Validate JD file"""
    return validate_and_save_file(file_path, 'jd')

