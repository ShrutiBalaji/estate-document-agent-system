#!/usr/bin/env python3
"""
CLI Interface for Multi-Agent Document Processing System

Usage:
    python cli.py process <document_file>
    python cli.py batch <directory>
    python cli.py stats
    python cli.py history <document_id>
"""

import argparse
import json
import sys
import os
from pathlib import Path
from master_routing_agent import MasterRoutingAgent


def process_single_document(master_agent, document_file):
    """Process a single document from file"""
    try:
        with open(document_file, 'r') as f:
            document_payload = json.load(f)
        
        print(f"Processing document: {document_file}")
        result = master_agent.process_document(document_payload)
        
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
        
        return result
        
    except FileNotFoundError:
        print(f"Error: File {document_file} not found")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {document_file}")
        return None
    except Exception as e:
        print(f"Error processing document: {str(e)}")
        return None


def process_batch(master_agent, directory):
    """Process all JSON files in a directory"""
    directory_path = Path(directory)
    if not directory_path.exists():
        print(f"Error: Directory {directory} not found")
        return
    
    json_files = list(directory_path.glob("*.json"))
    if not json_files:
        print(f"No JSON files found in {directory}")
        return
    
    print(f"Found {len(json_files)} JSON files to process")
    results = []
    
    for json_file in json_files:
        print(f"\n{'='*60}")
        result = process_single_document(master_agent, json_file)
        if result:
            results.append(result)
    
    # Show batch statistics
    if results:
        print(f"\n{'='*60}")
        print("BATCH PROCESSING COMPLETE")
        print(f"{'='*60}")
        
        compliant_count = sum(1 for r in results if r.is_compliant)
        print(f"📊 Total Documents: {len(results)}")
        print(f"✅ Compliant: {compliant_count}")
        print(f"❌ Non-Compliant: {len(results) - compliant_count}")
        print(f"📈 Compliance Rate: {compliant_count/len(results):.1%}")


def show_statistics(master_agent):
    """Show processing statistics"""
    stats = master_agent.get_processing_statistics()
    
    if "message" in stats:
        print(stats["message"])
        return
    
    print("📊 PROCESSING STATISTICS")
    print("="*40)
    print(f"Total Documents: {stats['total_documents']}")
    print(f"Compliant Documents: {stats['compliant_documents']}")
    print(f"Non-Compliant Documents: {stats['non_compliant_documents']}")
    print(f"Compliance Rate: {stats['compliance_rate']:.1%}")
    print(f"Average Processing Time: {stats['average_processing_time']:.3f} seconds")
    
    print(f"\n📋 Category Distribution:")
    for category, count in stats['category_distribution'].items():
        print(f"   • {category}: {count}")
    
    if stats['common_validation_errors']:
        print(f"\n🚨 Common Validation Errors:")
        for error, count in stats['common_validation_errors'].items():
            print(f"   • {error}: {count} occurrences")


def show_history(master_agent, document_id):
    """Show processing history for a specific document"""
    history = master_agent.get_document_history(document_id)
    
    if not history:
        print(f"No processing history found for document {document_id}")
        return
    
    print(f"📜 Processing History for Document: {document_id}")
    print("="*50)
    
    for i, result in enumerate(history, 1):
        print(f"\nProcessing #{i}:")
        print(f"  Category: {result.category.value}")
        print(f"  Compliant: {'Yes' if result.is_compliant else 'No'}")
        print(f"  Processing Time: {result.processing_time:.3f} seconds")
        
        if result.validation_errors:
            print(f"  Validation Errors: {len(result.validation_errors)}")
            for error in result.validation_errors:
                print(f"    • {error}")


def create_sample_document():
    """Create a sample document template"""
    sample_doc = {
        "id": "sample_doc_001",
        "document_type": "legal_document",
        "content": {
            "document_text": "LAST WILL AND TESTAMENT OF JOHN DOE\n\nI, John Doe, being of sound mind...",
            "testator_name": "John Doe",
            "date_signed": "2023-06-15"
        },
        "metadata": {
            "notarized": True,
            "has_seal": False
        }
    }
    
    with open("sample_document.json", "w") as f:
        json.dump(sample_doc, f, indent=2)
    
    print("✅ Created sample_document.json")
    print("You can modify this file and use it with: python cli.py process sample_document.json")


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Document Processing System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py process document.json
  python cli.py batch ./documents/
  python cli.py stats
  python cli.py history doc_001
  python cli.py sample
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Process single document
    process_parser = subparsers.add_parser('process', help='Process a single document')
    process_parser.add_argument('document_file', help='Path to JSON document file')
    
    # Process batch
    batch_parser = subparsers.add_parser('batch', help='Process all JSON files in a directory')
    batch_parser.add_argument('directory', help='Directory containing JSON files')
    
    # Show statistics
    subparsers.add_parser('stats', help='Show processing statistics')
    
    # Show history
    history_parser = subparsers.add_parser('history', help='Show processing history for a document')
    history_parser.add_argument('document_id', help='Document ID to look up')
    
    # Create sample
    subparsers.add_parser('sample', help='Create a sample document template')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize the master agent
    master_agent = MasterRoutingAgent()
    
    if args.command == 'process':
        process_single_document(master_agent, args.document_file)
    elif args.command == 'batch':
        process_batch(master_agent, args.directory)
    elif args.command == 'stats':
        show_statistics(master_agent)
    elif args.command == 'history':
        show_history(master_agent, args.document_id)
    elif args.command == 'sample':
        create_sample_document()


if __name__ == "__main__":
    main()
