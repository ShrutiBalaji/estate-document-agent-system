from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


class DocumentCategory(str, Enum):
    """Estate-related document categories with specific taxonomy codes"""
    DEATH_CERTIFICATE = "01.0000-50"
    WILL_OR_TRUST = "02.0300-50"
    PROPERTY_DEED = "03.0090-00"
    FINANCIAL_STATEMENT = "04.5000-00"
    TAX_DOCUMENT = "05.5000-70"
    MISCELLANEOUS = "00.0000-00"


class DocumentStatus(str, Enum):
    """Document processing status"""
    PENDING = "pending"
    CLASSIFIED = "classified"
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    ERROR = "error"


class Document(BaseModel):
    """Base document model"""
    id: str = Field(..., description="Unique document identifier")
    content: Dict[str, Any] = Field(..., description="Document content as key-value pairs")
    document_type: Optional[str] = Field(None, description="Original document type")
    category: Optional[DocumentCategory] = Field(None, description="Classified category")
    status: DocumentStatus = Field(default=DocumentStatus.PENDING, description="Processing status")
    validation_errors: List[str] = Field(default_factory=list, description="Validation errors")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class ClassificationResult(BaseModel):
    """Result from classification agent"""
    document_id: str
    category: DocumentCategory
    confidence: float = Field(..., ge=0.0, le=1.0)
    reasoning: str


class ComplianceResult(BaseModel):
    """Result from compliance agent"""
    document_id: str
    is_compliant: bool
    validation_errors: List[str] = Field(default_factory=list)
    required_fields_present: List[str] = Field(default_factory=list)
    missing_fields: List[str] = Field(default_factory=list)


class ProcessingResult(BaseModel):
    """Final processing result"""
    document_id: str
    category: DocumentCategory
    is_compliant: bool
    validation_errors: List[str]
    processing_time: float
    agent_logs: List[str] = Field(default_factory=list)
