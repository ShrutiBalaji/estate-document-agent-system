#!/usr/bin/env python3
"""
Classification Agent for Multi-Agent Document Processing System

This agent is responsible for classifying documents into estate-related categories
using the specified taxonomy codes and rule-based classification logic.
"""

import re
from typing import Dict, Any
from models import Document, DocumentCategory, ClassificationResult


class ClassificationAgent:
    """Agent responsible for classifying documents into estate-related categories"""
    
    def __init__(self):
        # Static taxonomy rules for document classification using the new category codes
        self.classification_rules = {
            DocumentCategory.DEATH_CERTIFICATE: {
                "keywords": ["certificate of death", "death certificate", "deceased", "date of death"],
                "required_fields": ["deceased_name", "date_of_death", "place_of_death"],
                "patterns": [r"certificate.*death", r"death.*certificate", r"deceased"]
            },
            DocumentCategory.WILL_OR_TRUST: {
                "keywords": ["last will", "testament", "trust agreement", "bequeath", "executor", "beneficiary", "trustor", "trustee"],
                "required_fields": ["testator_name", "executor_name", "date_signed"],
                "patterns": [r"last.*will.*testament", r"trust.*agreement", r"bequeath", r"trustor", r"trustee"]
            },
            DocumentCategory.PROPERTY_DEED: {
                "keywords": ["deed", "property", "real estate", "title", "ownership", "grantor", "grantee"],
                "required_fields": ["grantor_name", "grantee_name", "property_address"],
                "patterns": [r"deed", r"property.*deed", r"real.*estate"]
            },
            DocumentCategory.FINANCIAL_STATEMENT: {
                "keywords": ["bank statement", "account", "balance", "transaction", "deposit", "financial"],
                "required_fields": ["account_number", "account_holder", "balance"],
                "patterns": [r"bank.*statement", r"account.*number", r"balance"]
            },
            DocumentCategory.TAX_DOCUMENT: {
                "keywords": ["tax return", "irs", "income", "deduction", "filing", "tax"],
                "required_fields": ["taxpayer_name", "tax_year", "filing_status"],
                "patterns": [r"tax.*return", r"irs", r"income.*tax"]
            }
        }
    
    def classify_document(self, document: Document) -> ClassificationResult:
        """
        Classify a document based on its content and metadata
        
        Args:
            document: Document to classify
            
        Returns:
            ClassificationResult with category and confidence
        """
        content_text = self._extract_text_content(document.content)
        scores = {}
        
        # Score each category based on keyword matches and field presence
        for category, rules in self.classification_rules.items():
            score = 0.0
            
            # Check keyword matches
            keyword_matches = sum(1 for keyword in rules["keywords"] 
                                if keyword.lower() in content_text.lower())
            score += (keyword_matches / len(rules["keywords"])) * 0.4
            
            # Check pattern matches
            pattern_matches = sum(1 for pattern in rules["patterns"] 
                                if re.search(pattern, content_text, re.IGNORECASE))
            score += (pattern_matches / len(rules["patterns"])) * 0.3
            
            # Check required fields presence
            field_matches = sum(1 for field in rules["required_fields"] 
                              if field in document.content)
            score += (field_matches / len(rules["required_fields"])) * 0.3
            
            scores[category] = score
        
        # Find the best matching category
        if scores:
            best_category = max(scores, key=scores.get)
            confidence = scores[best_category]
            
            # If confidence is too low, classify as miscellaneous
            if confidence < 0.2:  # Lowered threshold for better classification
                best_category = DocumentCategory.MISCELLANEOUS
                confidence = 0.1
        else:
            best_category = DocumentCategory.MISCELLANEOUS
            confidence = 0.1
        
        # Generate reasoning
        reasoning = self._generate_reasoning(document, best_category, scores)
        
        return ClassificationResult(
            document_id=document.id,
            category=best_category,
            confidence=confidence,
            reasoning=reasoning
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
    
    def _generate_reasoning(self, document: Document, category: DocumentCategory, scores: Dict[DocumentCategory, float]) -> str:
        """Generate reasoning for the classification decision"""
        if category == DocumentCategory.MISCELLANEOUS:
            return "Document could not be confidently classified into any known category"
        
        rules = self.classification_rules[category]
        content_text = self._extract_text_content(document.content)
        
        # Find matched keywords
        matched_keywords = [kw for kw in rules["keywords"] 
                          if kw.lower() in content_text.lower()]
        
        # Find matched patterns
        matched_patterns = [pattern for pattern in rules["patterns"] 
                          if re.search(pattern, content_text, re.IGNORECASE)]
        
        # Find present fields
        present_fields = [field for field in rules["required_fields"] 
                         if field in document.content]
        
        reasoning_parts = [f"Classified as {category.value}"]
        
        if matched_keywords:
            reasoning_parts.append(f"Matched keywords: {', '.join(matched_keywords)}")
        
        if matched_patterns:
            reasoning_parts.append(f"Matched patterns: {', '.join(matched_patterns)}")
        
        if present_fields:
            reasoning_parts.append(f"Present fields: {', '.join(present_fields)}")
        
        reasoning_parts.append(f"Confidence score: {scores[category]:.2f}")
        
        return ". ".join(reasoning_parts)
