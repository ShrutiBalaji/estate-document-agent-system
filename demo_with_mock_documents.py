#!/usr/bin/env python3
"""
Multi-Agent Document Processing System Demo with Mock Documents

This demo showcases the three-agent system with mock input documents
that match the specified taxonomy and requirements.
"""

import json
from master_routing_agent import MasterRoutingAgent
from models import DocumentCategory


def print_separator(title: str):
    """Print a formatted separator with title"""
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)


def print_result(result):
    """Print processing result in a formatted way"""
    print(f"\n📄 Document ID: {result.document_id}")
    print(f"🏷️  Category Code: {result.category.value}")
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
    """Main demo function with mock documents"""
    print_separator("Multi-Agent Document Processing System Demo")
    print("Using specified taxonomy and mock input documents")
    
    # Initialize the master routing agent
    master_agent = MasterRoutingAgent()
    
    # Mock input documents based on user requirements
    mock_documents = [
        # 1. Death Certificate (Category: 01.0000-50)
        {
            "id": "death_cert_001",
            "document_type": "official_certificate",
            "content": {
                "document_text": """STATE OF NEW YORK
DEPARTMENT OF HEALTH
CERTIFICATE OF DEATH
Certificate Number: 2023-NY-00012345
1. Full Name of Deceased: Johnathan Edward Doe
2. Date of Death: January 1, 2023
3. Place of Death: New York-Presbyterian Hospital, New York, NY
4. Sex: Male
5. Age at Death: 76 years
6. Date of Birth: March 5, 1946
7. Social Security Number: 123-45-6789
8. Usual Residence: 789 Elm Street, Albany, NY 12207
9. Marital Status: Married
10. Name of Spouse: Margaret Anne Doe
11. Occupation: Retired Attorney
12. Informant Name: Michael Doe
13. Relationship to Deceased: Son
14. Cause of Death: Acute Myocardial Infarction
15. Certifying Physician: Dr. Linda Park, M.D.
16. Date Signed: January 2, 2023
Filed with the New York Department of Health
Date Received: January 3, 2023
Registrar: Helen T. Vaughn""",
                "deceased_name": "Johnathan Edward Doe",
                "date_of_death": "January 1, 2023",
                "place_of_death": "New York-Presbyterian Hospital, New York, NY",
                "certificate_number": "2023-NY-00012345"
            },
            "metadata": {
                "source": "New York Department of Health",
                "notarized": True,
                "has_seal": True
            }
        },
        
        # 2. Will Document (Category: 02.0300-50)
        {
            "id": "will_001",
            "document_type": "legal_document",
            "content": {
                "document_text": """LAST WILL AND TESTAMENT
OF
JANE ELIZABETH SMITH

I, Jane Elizabeth Smith, residing at 456 Oak Avenue, Albany, New York, being of sound mind and memory, do hereby make, publish, and declare this to be my Last Will and Testament.

ARTICLE I - EXECUTOR
I hereby nominate, constitute, and appoint my son, Robert Michael Smith, as Executor of this Will.

ARTICLE II - BENEFICIARIES
I give, devise, and bequeath all of my property, both real and personal, to my children, Robert Michael Smith and Sarah Elizabeth Johnson, in equal shares.

ARTICLE III - WITNESSES
This Will was signed in the presence of two witnesses who also signed in my presence.

Dated: June 15, 2023

/s/ Jane Elizabeth Smith
Testator

/s/ Alice Brown
Witness

/s/ Charles Wilson
Witness""",
                "testator_name": "Jane Elizabeth Smith",
                "executor_name": "Robert Michael Smith",
                "date_signed": "June 15, 2023",
                "witnesses": ["Alice Brown", "Charles Wilson"]
            },
            "metadata": {
                "notarized": True,
                "has_seal": False
            }
        },
        
        # 3. Trust Agreement (Category: 02.0300-50)
        {
            "id": "trust_001",
            "document_type": "legal_document",
            "content": {
                "document_text": """TRUST AGREEMENT
REVOCABLE LIVING TRUST

This Trust Agreement is made on this 20th day of March, 2023, by and between:

TRUSTOR: William James Johnson, residing at 789 Pine Street, Albany, New York

TRUSTEE: William James Johnson, as Trustee

TRUST NAME: Johnson Family Trust

ARTICLE I - TRUST PROPERTY
The Trustor hereby transfers to the Trustee all property described in Schedule A attached hereto.

ARTICLE II - DISTRIBUTION
Upon the death of the Trustor, the Trustee shall distribute the trust property to the beneficiaries as specified in Schedule B.

Dated: March 20, 2023

/s/ William James Johnson
Trustor and Trustee""",
                "trustor_name": "William James Johnson",
                "trustee_name": "William James Johnson",
                "trust_name": "Johnson Family Trust",
                "date_established": "March 20, 2023"
            },
            "metadata": {
                "notarized": True,
                "has_seal": False
            }
        },
        
        # 4. Property Deed (Category: 03.0090-00)
        {
            "id": "deed_001",
            "document_type": "legal_document",
            "content": {
                "document_text": """WARRANTY DEED

This Warranty Deed is made on this 10th day of July, 2023, by and between:

GRANTOR: Margaret Anne Doe, a single person, residing at 789 Elm Street, Albany, NY 12207

GRANTEE: David Robert Wilson, a single person, residing at 321 Maple Drive, Albany, NY 12208

PROPERTY DESCRIPTION:
Lot 15, Block 7, Subdivision of Oakwood Estates, located at 456 Oakwood Lane, Albany, NY 12209

CONSIDERATION: $350,000.00

Dated: July 10, 2023

/s/ Margaret Anne Doe
Grantor

/s/ David Robert Wilson
Grantee""",
                "grantor_name": "Margaret Anne Doe",
                "grantee_name": "David Robert Wilson",
                "property_address": "456 Oakwood Lane, Albany, NY 12209",
                "date_recorded": "July 10, 2023"
            },
            "metadata": {
                "notarized": True,
                "has_seal": True
            }
        },
        
        # 5. Financial Statement (Category: 04.5000-00)
        {
            "id": "financial_001",
            "document_type": "financial_document",
            "content": {
                "document_text": """BANK STATEMENT
Albany National Bank
Account Number: 1234567890
Account Holder: Michael Brown
Statement Period: December 1-31, 2023

Beginning Balance: $25,000.00
Ending Balance: $25,000.50

Transactions:
12/15/2023 - Deposit: $1,000.00
12/20/2023 - Withdrawal: $500.00
12/25/2023 - Service Fee: $0.50

Current Balance: $25,000.50""",
                "account_number": "1234567890",
                "account_holder": "Michael Brown",
                "balance": 25000.50,
                "statement_date": "December 31, 2023"
            },
            "metadata": {
                "bank_name": "Albany National Bank",
                "notarized": False,
                "has_seal": False
            }
        },
        
        # 6. Tax Document (Category: 05.5000-70)
        {
            "id": "tax_001",
            "document_type": "tax_document",
            "content": {
                "document_text": """FORM 1040 - U.S. INDIVIDUAL INCOME TAX RETURN
Tax Year: 2023

Taxpayer Information:
Name: Lisa Anderson
Social Security Number: 987-65-4321
Filing Status: Single

Income:
Wages, salaries, tips: $75,000.00
Total Income: $75,000.00

Deductions:
Standard Deduction: $13,850.00

Taxable Income: $61,150.00
Total Tax: $9,000.00

Dated: April 15, 2024

/s/ Lisa Anderson
Taxpayer""",
                "taxpayer_name": "Lisa Anderson",
                "tax_year": 2023,
                "filing_status": "single",
                "total_income": 75000
            },
            "metadata": {
                "form_type": "1040",
                "notarized": False,
                "has_seal": False
            }
        },
        
        # 7. Invalid Death Certificate (missing required content)
        {
            "id": "invalid_death_001",
            "document_type": "official_certificate",
            "content": {
                "document_text": """STATE OF NEW YORK
DEPARTMENT OF HEALTH
OFFICIAL DOCUMENT
Certificate Number: 2023-NY-00012346

This document certifies the passing of Johnathan Edward Doe
on January 1, 2023 at New York-Presbyterian Hospital.

Signed by: Dr. Linda Park, M.D.
Date: January 2, 2023""",
                "deceased_name": "Johnathan Edward Doe",
                "date_of_death": "January 1, 2023",
                "place_of_death": "New York-Presbyterian Hospital, New York, NY"
            },
            "metadata": {
                "source": "New York Department of Health",
                "notarized": True,
                "has_seal": True
            }
        },
        
        # 8. Miscellaneous Document (Category: 00.0000-00)
        {
            "id": "misc_001",
            "document_type": "unknown_type",
            "content": {
                "document_text": """GENERAL CORRESPONDENCE

Dear Sir/Madam,

This is a general letter regarding estate planning services.
We would like to schedule a consultation to discuss your needs.

Please contact us at your earliest convenience.

Best regards,
Estate Planning Associates""",
                "title": "General Correspondence",
                "description": "Letter about estate planning services"
            },
            "metadata": {
                "sender": "Estate Planning Associates",
                "notarized": False,
                "has_seal": False
            }
        }
    ]
    
    # Process each document
    for i, doc_payload in enumerate(mock_documents, 1):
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
    sample_doc_id = "death_cert_001"
    history = master_agent.get_document_history(sample_doc_id)
    
    if history:
        print(f"📜 Processing history for document {sample_doc_id}:")
        for result in history:
            print(f"   • Category: {result.category.value}, Compliant: {result.is_compliant}")
    else:
        print(f"No history found for document {sample_doc_id}")
    
    print_separator("Demo Complete")
    print("The multi-agent system successfully processed mock documents!")
    print("Key Features Demonstrated:")
    print("  • Master Routing Agent: Coordinated workflow between agents")
    print("  • Classification Agent: Used specified taxonomy codes")
    print("  • Compliance Agent: Enforced validation rules for Death Certificate and Will/Trust")
    print("  • Bypass validation for other categories (Property Deed, Financial, Tax, Miscellaneous)")


if __name__ == "__main__":
    main()
