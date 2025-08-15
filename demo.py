#!/usr/bin/env python3
"""
Multi-Agent Document Processing System Demo

This demo showcases the three-agent system:
1. Master Routing Agent - coordinates the workflow
2. Classification Agent - categorizes documents
3. Compliance Agent - validates document compliance
"""

import json
from master_routing_agent import MasterRoutingAgent
from models import DocumentCategory


def print_separator(title: str):
    """Print a formatted separator with title"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)


def print_result(result):
    """Print processing result in a formatted way"""
    print(f"\n📄 Document ID: {result.document_id}")
    print(f"🏷️  Category: {result.category.value if result.category else 'Unknown'}")
    print(f"✅ Compliant: {'Yes' if result.is_compliant else 'No'}")
    print(f"⏱️  Processing Time: {result.processing_time:.3f} seconds")
    
    if result.validation_errors:
        print(f"❌ Validation Errors ({len(result.validation_errors)}):")
        for error in result.validation_errors:
            print(f"   • {error}")
    else:
        print("✅ No validation errors")
    
    print("\n📋 Processing Log:")
    for log in result.agent_logs:
        print(f"   {log}")


def main():
    """Main demo function"""
    print_separator("Multi-Agent Document Processing System Demo")
    
    # Initialize the master routing agent
    master_agent = MasterRoutingAgent()
    
    # Sample document payloads for different scenarios
    sample_documents = [
        # Valid Death Certificate
        {
            "id": "doc_001",
            "document_type": "official_certificate",
            "content": {
                "deceased_name": "John Smith",
                "date_of_death": "2023-12-15",
                "place_of_death": "General Hospital, New York",
                "cause_of_death": "Natural causes"
            },
            "metadata": {
                "notarized": True,
                "has_seal": True
            }
        },
        
        # Valid Will
        {
            "id": "doc_002",
            "document_type": "legal_document",
            "content": {
                "testator_name": "Jane Doe",
                "executor_name": "Robert Johnson",
                "date_signed": "2023-06-20",
                "witnesses": ["Alice Brown", "Charlie Wilson"]
            },
            "metadata": {
                "notarized": True,
                "has_seal": False
            }
        },
        
        # Invalid Will (missing witnesses)
        {
            "id": "doc_003",
            "document_type": "legal_document",
            "content": {
                "testator_name": "Mary Johnson",
                "executor_name": "David Smith",
                "date_signed": "2023-08-10",
                "witnesses": ["Only One Witness"]  # Need at least 2
            },
            "metadata": {
                "notarized": True,
                "has_seal": False
            }
        },
        
        # Valid Life Insurance Policy
        {
            "id": "doc_004",
            "document_type": "insurance_document",
            "content": {
                "insured_name": "Sarah Wilson",
                "policy_number": "LIFE-123456",
                "death_benefit": 500000,
                "premium_amount": 150.00
            },
            "metadata": {
                "notarized": False,
                "has_seal": False
            }
        },
        
        # Valid Bank Statement
        {
            "id": "doc_005",
            "document_type": "financial_document",
            "content": {
                "account_number": "1234567890",
                "account_holder": "Michael Brown",
                "balance": 25000.50,
                "statement_date": "2023-12-31"
            },
            "metadata": {
                "notarized": False,
                "has_seal": False
            }
        },
        
        # Invalid Property Deed (missing required fields)
        {
            "id": "doc_006",
            "document_type": "legal_document",
            "content": {
                "grantor_name": "Emily Davis",
                "grantee_name": "Frank Miller",
                # Missing property_address and date_recorded
            },
            "metadata": {
                "notarized": True,
                "has_seal": True
            }
        },
        
        # Valid Tax Return
        {
            "id": "doc_007",
            "document_type": "tax_document",
            "content": {
                "taxpayer_name": "Lisa Anderson",
                "tax_year": 2023,
                "filing_status": "single",
                "total_income": 75000
            },
            "metadata": {
                "notarized": False,
                "has_seal": False
            }
        },
        
        # Unknown document type
        {
            "id": "doc_008",
            "document_type": "unknown_type",
            "content": {
                "title": "Random Document",
                "description": "This is a document that doesn't match any known category",
                "random_field": "random_value"
            },
            "metadata": {}
        }
    ]
    
    # Process each document
    for i, doc_payload in enumerate(sample_documents, 1):
        print_separator(f"Processing Document {i}: {doc_payload['id']}")
        
        # Process the document
        result = master_agent.process_document(doc_payload)
        
        # Print the result
        print_result(result)
    
    # Show processing statistics
    print_separator("Processing Statistics")
    stats = master_agent.get_processing_statistics()
    
    print(f"📊 Total Documents Processed: {stats['total_documents']}")
    print(f"✅ Compliant Documents: {stats['compliant_documents']}")
    print(f"❌ Non-Compliant Documents: {stats['non_compliant_documents']}")
    print(f"📈 Compliance Rate: {stats['compliance_rate']:.1%}")
    print(f"⏱️  Average Processing Time: {stats['average_processing_time']:.3f} seconds")
    
    print(f"\n📋 Category Distribution:")
    for category, count in stats['category_distribution'].items():
        print(f"   • {category}: {count}")
    
    if stats['common_validation_errors']:
        print(f"\n🚨 Common Validation Errors:")
        for error, count in stats['common_validation_errors'].items():
            print(f"   • {error}: {count} occurrences")
    
    # Demonstrate document history lookup
    print_separator("Document History Lookup")
    sample_doc_id = "doc_002"  # The valid will
    history = master_agent.get_document_history(sample_doc_id)
    
    if history:
        print(f"📜 Processing history for document {sample_doc_id}:")
        for result in history:
            print(f"   • Category: {result.category.value}, Compliant: {result.is_compliant}")
    else:
        print(f"No history found for document {sample_doc_id}")
    
    print_separator("Demo Complete")
    print("The multi-agent system successfully processed various document types!")
    print("Each agent performed its specialized role:")
    print("  • Master Routing Agent: Coordinated the workflow")
    print("  • Classification Agent: Categorized documents using estate-related taxonomy")
    print("  • Compliance Agent: Validated documents against strict rules")


if __name__ == "__main__":
    main()

