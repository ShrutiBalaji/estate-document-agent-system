import re
from datetime import datetime
from typing import Dict, Any, List
from models import Document, DocumentCategory, ComplianceResult


class ComplianceAgent:
    """Agent responsible for validating document compliance based on classification"""
    
    def __init__(self):
        # Simplified validation rules based on user requirements
        self.validation_rules = {
            DocumentCategory.DEATH_CERTIFICATE: {
                "required_content": ["certificate of death", "date of death"],
                "required_fields": ["deceased_name", "date_of_death"],
                "field_validators": {
                    "deceased_name": self._validate_name,
                    "date_of_death": self._validate_date
                }
            },
            DocumentCategory.WILL_OR_TRUST: {
                "required_content": [["last will and testament", "trust agreement"]],  # Either one is sufficient
                "required_fields": ["testator_name", "date_signed"],
                "field_validators": {
                    "testator_name": self._validate_name,
                    "date_signed": self._validate_date
                }
            }
        }
    
    def validate_document(self, document: Document) -> ComplianceResult:
        """
        Validate document compliance based on its classification
        
        Args:
            document: Document to validate
            
        Returns:
            ComplianceResult with validation status and errors
        """
        if not document.category:
            return ComplianceResult(
                document_id=document.id,
                is_compliant=False,
                validation_errors=["Document category is not classified"]
            )
        
        # For categories other than Death Certificate and Will or Trust, bypass with valid true
        if document.category not in [DocumentCategory.DEATH_CERTIFICATE, DocumentCategory.WILL_OR_TRUST]:
            return ComplianceResult(
                document_id=document.id,
                is_compliant=True,
                validation_errors=[],
                required_fields_present=[],
                missing_fields=[]
            )
        
        rules = self.validation_rules.get(document.category)
        if not rules:
            return ComplianceResult(
                document_id=document.id,
                is_compliant=False,
                validation_errors=[f"No validation rules found for category: {document.category}"]
            )
        
        validation_errors = []
        required_fields_present = []
        missing_fields = []
        
        # Check required content in document text
        content_text = self._extract_text_content(document.content)
        for required_content_group in rules["required_content"]:
            if isinstance(required_content_group, list):
                # This is a group where any one item is sufficient
                group_satisfied = any(
                    content.lower() in content_text.lower() 
                    for content in required_content_group
                )
                if not group_satisfied:
                    validation_errors.append(f"Required content group '{required_content_group}' not found in document")
            else:
                # This is a single required content item
                if required_content_group.lower() not in content_text.lower():
                    validation_errors.append(f"Required content '{required_content_group}' not found in document")
        
        # Check required fields
        for field in rules["required_fields"]:
            if field in document.content:
                required_fields_present.append(field)
                
                # Validate field value if validator exists
                if field in rules["field_validators"]:
                    validator = rules["field_validators"][field]
                    field_value = document.content[field]
                    try:
                        if not validator(field_value):
                            validation_errors.append(f"Field '{field}' failed validation")
                    except Exception as e:
                        validation_errors.append(f"Field '{field}' validation error: {str(e)}")
            else:
                missing_fields.append(field)
                validation_errors.append(f"Required field '{field}' is missing")
        
        is_compliant = len(validation_errors) == 0
        
        return ComplianceResult(
            document_id=document.id,
            is_compliant=is_compliant,
            validation_errors=validation_errors,
            required_fields_present=required_fields_present,
            missing_fields=missing_fields
        )
    
    def _extract_text_content(self, content: Dict[str, Any]) -> str:
        """Extract text content from document content dictionary"""
        text_parts = []
        
        for key, value in content.items():
            if isinstance(value, str):
                text_parts.append(f"{key}: {value}")
            elif isinstance(value, (int, float)):
                text_parts.append(f"{key}: {value}")
            elif isinstance(value, dict):
                text_parts.append(f"{key}: {str(value)}")
            elif isinstance(value, list):
                text_parts.append(f"{key}: {', '.join(map(str, value))}")
        
        return " ".join(text_parts)
    
    # Field validation methods
    def _validate_name(self, value: Any) -> bool:
        """Validate name field"""
        if not isinstance(value, str):
            return False
        # Name should be at least 2 characters and contain letters
        return len(value.strip()) >= 2 and any(c.isalpha() for c in value)
    
    def _validate_date(self, value: Any) -> bool:
        """Validate date field"""
        if not isinstance(value, str):
            return False
        try:
            # Try common date formats
            for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%B %d, %Y", "%d %B %Y"]:
                try:
                    datetime.strptime(value, fmt)
                    return True
                except ValueError:
                    continue
            return False
        except:
            return False
