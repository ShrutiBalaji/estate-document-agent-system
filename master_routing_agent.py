import time
import uuid
from typing import Dict, Any, List
from models import Document, DocumentStatus, ProcessingResult
from classification_agent import ClassificationAgent
from compliance_agent import ComplianceAgent


class MasterRoutingAgent:
    """Master agent that coordinates document processing workflow"""
    
    def __init__(self):
        self.classification_agent = ClassificationAgent()
        self.compliance_agent = ComplianceAgent()
        self.processing_history: List[ProcessingResult] = []
    
    def process_document(self, document_payload: Dict[str, Any]) -> ProcessingResult:
        """
        Main entry point for document processing
        
        Args:
            document_payload: Raw document payload from external system
            
        Returns:
            ProcessingResult with complete processing information
        """
        start_time = time.time()
        agent_logs = []
        
        try:
            # Step 1: Create Document object from payload
            agent_logs.append("Step 1: Creating Document object from payload")
            document = self._create_document_from_payload(document_payload)
            
            # Step 2: Route to Classification Agent
            agent_logs.append("Step 2: Routing to Classification Agent")
            classification_result = self.classification_agent.classify_document(document)
            document.category = classification_result.category
            document.status = DocumentStatus.CLASSIFIED
            
            agent_logs.append(f"Classification result: {classification_result.category.value} "
                            f"(confidence: {classification_result.confidence:.2f})")
            agent_logs.append(f"Classification reasoning: {classification_result.reasoning}")
            
            # Step 3: Route to Compliance Agent
            agent_logs.append("Step 3: Routing to Compliance Agent")
            compliance_result = self.compliance_agent.validate_document(document)
            
            # Update document status based on compliance
            if compliance_result.is_compliant:
                document.status = DocumentStatus.COMPLIANT
                agent_logs.append("Document is COMPLIANT")
            else:
                document.status = DocumentStatus.NON_COMPLIANT
                agent_logs.append(f"Document is NON-COMPLIANT: {len(compliance_result.validation_errors)} errors")
                for error in compliance_result.validation_errors:
                    agent_logs.append(f"  - {error}")
            
            # Step 4: Generate final result
            processing_time = time.time() - start_time
            
            result = ProcessingResult(
                document_id=document.id,
                category=document.category,
                is_compliant=compliance_result.is_compliant,
                validation_errors=compliance_result.validation_errors,
                processing_time=processing_time,
                agent_logs=agent_logs
            )
            
            # Store in processing history
            self.processing_history.append(result)
            
            return result
            
        except Exception as e:
            # Handle any errors in the processing pipeline
            processing_time = time.time() - start_time
            agent_logs.append(f"ERROR: {str(e)}")
            
            result = ProcessingResult(
                document_id=document_payload.get("id", "unknown"),
                category=document.category if 'document' in locals() else None,
                is_compliant=False,
                validation_errors=[f"Processing error: {str(e)}"],
                processing_time=processing_time,
                agent_logs=agent_logs
            )
            
            self.processing_history.append(result)
            return result
    
    def _create_document_from_payload(self, payload: Dict[str, Any]) -> Document:
        """Create a Document object from the incoming payload"""
        document_id = payload.get("id", str(uuid.uuid4()))
        content = payload.get("content", {})
        document_type = payload.get("document_type")
        metadata = payload.get("metadata", {})
        
        return Document(
            id=document_id,
            content=content,
            document_type=document_type,
            metadata=metadata
        )
    
    def get_processing_statistics(self) -> Dict[str, Any]:
        """Get statistics about processed documents"""
        if not self.processing_history:
            return {"message": "No documents processed yet"}
        
        total_documents = len(self.processing_history)
        compliant_documents = sum(1 for result in self.processing_history if result.is_compliant)
        non_compliant_documents = total_documents - compliant_documents
        
        # Category distribution
        category_counts = {}
        for result in self.processing_history:
            if result.category:
                category = result.category.value
                category_counts[category] = category_counts.get(category, 0) + 1
        
        # Average processing time
        avg_processing_time = sum(result.processing_time for result in self.processing_history) / total_documents
        
        # Common validation errors
        all_errors = []
        for result in self.processing_history:
            all_errors.extend(result.validation_errors)
        
        error_counts = {}
        for error in all_errors:
            error_counts[error] = error_counts.get(error, 0) + 1
        
        return {
            "total_documents": total_documents,
            "compliant_documents": compliant_documents,
            "non_compliant_documents": non_compliant_documents,
            "compliance_rate": compliant_documents / total_documents,
            "category_distribution": category_counts,
            "average_processing_time": avg_processing_time,
            "common_validation_errors": dict(sorted(error_counts.items(), 
                                                   key=lambda x: x[1], reverse=True)[:5])
        }
    
    def get_document_history(self, document_id: str) -> List[ProcessingResult]:
        """Get processing history for a specific document"""
        return [result for result in self.processing_history if result.document_id == document_id]
    
    def clear_history(self):
        """Clear processing history"""
        self.processing_history.clear()

