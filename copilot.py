#!/usr/bin/env python3
"""
CBN Compliance Copilot
The Regulatory AI for Nigerian Fintechs

This tool helps Nigerian Fintech startups navigate CBN regulations
by providing instant answers to compliance questions.
"""

import os
import re
from typing import List, Dict, Optional
from pathlib import Path


class ComplianceCopilot:
    """
    Main AI engine for CBN compliance checking
    
    Features:
    - Document parsing and indexing
    - Semantic search through regulations
    - Context-aware answers
    - Source attribution
    """
    
    def __init__(self, documents_dir: str = 'documents/'):
        """
        Initialize the compliance copilot
        
        Args:
            documents_dir: Path to directory containing CBN documents
        """
        self.documents_dir = Path(documents_dir)
        self.documents = {}
        self.index = {}
        self.last_query_citations = []
        
        # Load all documents
        self.load_documents()
        self.build_index()
    
    def load_documents(self):
        """Load all text documents from the documents directory"""
        if not self.documents_dir.exists():
            print(f"⚠️  Warning: Documents directory '{self.documents_dir}' not found")
            self.documents_dir.mkdir(parents=True, exist_ok=True)
            return
        
        supported_extensions = ['.txt', '.md']
        loaded_count = 0
        
        for file_path in self.documents_dir.glob('*'):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        self.documents[file_path.name] = content
                        loaded_count += 1
                        print(f"✅ Loaded: {file_path.name}")
                except Exception as e:
                    print(f"⚠️  Error loading {file_path.name}: {e}")
        
        if loaded_count == 0:
            print("⚠️  No documents found. Add CBN policy files to the 'documents/' folder.")
        else:
            print(f"\n📚 Total documents loaded: {loaded_count}")
    
    def build_index(self):
        """Build a search index from loaded documents"""
        for doc_name, content in self.documents.items():
            # Simple word-based indexing
            words = re.findall(r'\b\w+\b', content.lower())
            
            for word in set(words):
                if word not in self.index:
                    self.index[word] = []
                self.index[word].append(doc_name)
    
    def query(self, question: str) -> str:
        """
        Ask a compliance question and get an AI-powered answer
        
        Args:
            question: Natural language compliance question
            
        Returns:
            Answer with citations
            
        Example:
            >>> copilot.query("Do crypto exchanges need BVN verification?")
            "According to CBN Crypto Policy..."
        """
        print(f"\n🔍 Query: {question}")
        print("=" * 60)
        
        # Reset citations
        self.last_query_citations = []
        
        # Find relevant documents
        relevant_docs = self.search(question)
        
        if not relevant_docs:
            return "❌ No relevant CBN regulations found. Try rephrasing your question or add more documents."
        
        # Extract relevant sections
        answer_parts = []
        
        for doc_name, sections in relevant_docs.items():
            for section in sections[:3]:  # Top 3 matches per document
                answer_parts.append(section)
                self.last_query_citations.append({
                    'document': doc_name,
                    'text': section[:100] + '...'
                })
        
        if not answer_parts:
            return "❌ Could not find specific answer. Try a more specific question."
        
        # Generate answer
        answer = self.generate_answer(question, answer_parts)
        
        return answer
    
    def search(self, query: str) -> Dict[str, List[str]]:
        """
        Search through documents for relevant sections
        
        Args:
            query: Search query
            
        Returns:
            Dictionary mapping document names to relevant sections
        """
        # Extract keywords from query
        keywords = re.findall(r'\b\w{4,}\b', query.lower())
        
        # Find documents containing these keywords
        doc_scores = {}
        
        for keyword in keywords:
            if keyword in self.index:
                for doc_name in self.index[keyword]:
                    doc_scores[doc_name] = doc_scores.get(doc_name, 0) + 1
        
        # Get top documents
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Extract relevant sections from top documents
        results = {}
        
        for doc_name, score in sorted_docs[:3]:  # Top 3 documents
            content = self.documents[doc_name]
            sections = self.extract_relevant_sections(content, keywords)
            
            if sections:
                results[doc_name] = sections
        
        return results
    
    def extract_relevant_sections(self, content: str, keywords: List[str]) -> List[str]:
        """
        Extract sections from document that contain the keywords
        
        Args:
            content: Document content
            keywords: List of keywords to search for
            
        Returns:
            List of relevant text sections
        """
        # Split into sentences
        sentences = re.split(r'[.!?]+', content)
        
        relevant = []
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            
            # Check if sentence contains any keywords
            matches = sum(1 for keyword in keywords if keyword in sentence_lower)
            
            if matches >= 1:  # At least one keyword match
                # Get context (surrounding sentences)
                idx = sentences.index(sentence)
                start = max(0, idx - 1)
                end = min(len(sentences), idx + 2)
                
                context = ' '.join(sentences[start:end]).strip()
                
                if context and len(context) > 20:
                    relevant.append(context)
        
        return relevant[:5]  # Return top 5 matches
    
    def generate_answer(self, question: str, sections: List[str]) -> str:
        """
        Generate a natural language answer from relevant sections
        
        Args:
            question: Original question
            sections: Relevant document sections
            
        Returns:
            Formatted answer
        """
        answer = "📋 **Answer:**\n\n"
        
        # Add most relevant section
        answer += f"{sections[0]}\n\n"
        
        # Add citations
        if self.last_query_citations:
            answer += "📚 **Sources:**\n"
            for i, citation in enumerate(self.last_query_citations[:3], 1):
                answer += f"{i}. {citation['document']}\n"
        
        return answer
    
    def get_citations(self) -> List[Dict]:
        """Get citations from the last query"""
        return self.last_query_citations
    
    def list_documents(self) -> List[str]:
        """List all loaded documents"""
        return list(self.documents.keys())


def main():
    """Command-line interface"""
    import sys
    
    print("⚖️  CBN Compliance Copilot - The Regulatory AI")
    print("=" * 60)
    
    # Initialize copilot
    copilot = ComplianceCopilot()
    
    if len(sys.argv) < 2:
        print("\n📖 Usage:")
        print("  python copilot.py 'Your compliance question here'")
        print("\n💡 Examples:")
        print("  python copilot.py 'Do I need BVN verification for crypto exchanges?'")
        print("  python copilot.py 'What are KYC requirements for payment apps?'")
        print("  python copilot.py 'Can I operate a P2P lending platform?'")
        print("\n📚 Loaded documents:")
        for doc in copilot.list_documents():
            print(f"  • {doc}")
        return
    
    # Get question from command line
    question = ' '.join(sys.argv[1:])
    
    # Query copilot
    answer = copilot.query(question)
    
    # Print answer
    print(f"\n{answer}")
    print("\n" + "=" * 60)
    print("⚠️  Disclaimer: Always consult a licensed lawyer for official advice.")


if __name__ == '__main__':
    main()
