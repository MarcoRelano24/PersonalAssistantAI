import os
import uuid
from typing import List, Dict, Any, Optional
import chromadb
from sentence_transformers import SentenceTransformer
import PyPDF2
import docx
import pandas as pd
from datetime import datetime

class DocumentService:
    def __init__(self):
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path="./data/chroma")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    async def process_document(self, file_path: str, filename: str) -> bool:
        """Process and store document in the vector database"""
        try:
            print(f"Processing document: {filename} at {file_path}")
            
            # Check if file exists
            if not os.path.exists(file_path):
                print(f"File does not exist: {file_path}")
                return False
            
            # Extract text based on file type
            text_content = self._extract_text(file_path)
            print(f"Extracted text length: {len(text_content) if text_content else 0}")
            
            if not text_content:
                print(f"No text content extracted from {filename}")
                return False
            
            # Split into chunks for better retrieval
            chunks = self._split_text(text_content, chunk_size=1000, overlap=200)
            print(f"Created {len(chunks)} chunks")
            
            # Generate embeddings and store
            doc_id = str(uuid.uuid4())
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc_id}_{i}"
                embedding = self.embedding_model.encode(chunk).tolist()
                
                self.collection.add(
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[{
                        "filename": filename,
                        "doc_id": doc_id,
                        "chunk_index": i,
                        "created_at": datetime.now().isoformat()
                    }],
                    ids=[chunk_id]
                )
            
            print(f"Successfully processed {filename} with {len(chunks)} chunks")
            return True
            
        except Exception as e:
            print(f"Error processing document {filename}: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _extract_text(self, file_path: str) -> str:
        """Extract text from various file formats"""
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            print(f"Processing file with extension: {file_extension}")
            
            if file_extension == '.pdf':
                return self._extract_pdf_text(file_path)
            elif file_extension == '.docx':
                return self._extract_docx_text(file_path)
            elif file_extension in ['.xlsx', '.xls']:
                return self._extract_excel_text(file_path)
            elif file_extension == '.csv':
                return self._extract_csv_text(file_path)
            elif file_extension == '.txt':
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            else:
                print(f"Unsupported file extension: {file_extension}")
                return ""
                
        except Exception as e:
            print(f"Error extracting text from {file_path}: {e}")
            import traceback
            traceback.print_exc()
            return ""
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
            return ""
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
            return ""
    
    def _extract_excel_text(self, file_path: str) -> str:
        """Extract text from Excel file"""
        try:
            print(f"Attempting to read Excel file: {file_path}")
            # Try reading all sheets
            excel_file = pd.ExcelFile(file_path)
            print(f"Excel sheets found: {excel_file.sheet_names}")
            
            all_text = []
            for sheet_name in excel_file.sheet_names:
                print(f"Processing sheet: {sheet_name}")
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                print(f"Sheet {sheet_name} shape: {df.shape}")
                
                # Convert DataFrame to text representation with better formatting
                sheet_text = f"Sheet: {sheet_name}\n"
                # Use to_csv for more compact text representation
                csv_text = df.to_csv(index=False, sep='\t')
                sheet_text += csv_text + "\n\n"
                all_text.append(sheet_text)
            
            combined_text = "\n".join(all_text)
            print(f"Total extracted text length: {len(combined_text)}")
            return combined_text
            
        except Exception as e:
            print(f"Error reading Excel {file_path}: {e}")
            import traceback
            traceback.print_exc()
            return ""

    def _extract_csv_text(self, file_path: str) -> str:
        """Extract text from CSV file"""
        try:
            print(f"Attempting to read CSV file: {file_path}")
            df = pd.read_csv(file_path)
            print(f"CSV shape: {df.shape}")
            
            # Convert DataFrame to text representation
            text = df.to_csv(index=False, sep='\t')
            print(f"Total extracted text length: {len(text)}")
            return text
            
        except Exception as e:
            print(f"Error reading CSV {file_path}: {e}")
            import traceback
            traceback.print_exc()
            return ""
    
    def _split_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into chunks with overlap"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        text_length = len(text)
        
        # For very large texts, use a generator approach to avoid memory issues
        while start < text_length:
            end = min(start + chunk_size, text_length)
            
            # Try to break at a sentence or word boundary
            if end < text_length:
                # Look for sentence endings
                sentence_end = text.rfind('.', start, end)
                if sentence_end > start:
                    end = sentence_end + 1
                else:
                    # Look for word boundaries
                    word_end = text.rfind(' ', start, end)
                    if word_end > start:
                        end = word_end
            
            # Extract chunk and strip whitespace
            chunk = text[start:end].strip()
            if chunk:  # Only add non-empty chunks
                chunks.append(chunk)
            
            # Move to next chunk with overlap
            start = end - overlap if end - overlap > start else end
            
            # Prevent infinite loop
            if start >= text_length:
                break
                
            # Memory safety: limit total chunks to prevent memory exhaustion
            if len(chunks) > 1000:  # Max 1000 chunks per document
                print(f"Warning: Document too large, limiting to {len(chunks)} chunks")
                break
        
        print(f"Split text into {len(chunks)} chunks")
        return chunks
    
    async def search_documents(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search documents using semantic similarity"""
        try:
            # Generate embedding for the query
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Check if collection is empty
            if self.collection.count() == 0:
                return []
            
            # Perform similarity search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(limit, self.collection.count())
            )
            
            # Get current year for temporal relevance
            current_year = datetime.now().year
            
            # Enhanced scoring with keyword matching and temporal relevance
            scored_results = []
            query_lower = query.lower()
            query_keywords = set(query_lower.split())
            
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0], 
                results['metadatas'][0], 
                results['distances'][0]
            )):
                doc_lower = doc.lower()
                
                # Base similarity score (convert distance to similarity)
                similarity_score = 1 - distance
                
                # Keyword matching bonus
                doc_keywords = set(doc_lower.split())
                keyword_overlap = len(query_keywords.intersection(doc_keywords))
                keyword_bonus = keyword_overlap * 0.1
                
                # Exact phrase matching bonus
                phrase_bonus = 0.2 if query_lower in doc_lower else 0
                
                # Current year relevance bonus
                year_bonus = 0.15 if str(current_year) in doc else 0
                
                # Combine scores
                final_score = similarity_score + keyword_bonus + phrase_bonus + year_bonus
                
                scored_results.append({
                    'content': doc,
                    'metadata': metadata,
                    'score': final_score,
                    'similarity': similarity_score
                })
            
            # Sort by final score and return
            scored_results.sort(key=lambda x: x['score'], reverse=True)
            return scored_results
            
        except Exception as e:
            print(f"Error searching documents: {e}")
            return []
    
    async def delete_document(self, filename: str) -> bool:
        """Delete all chunks of a document from the vector database"""
        try:
            # Get all documents with the specified filename
            all_docs = self.collection.get()
            
            if not all_docs['metadatas']:
                return False
            
            # Find document IDs to delete
            ids_to_delete = []
            for i, metadata in enumerate(all_docs['metadatas']):
                if metadata.get('filename') == filename:
                    ids_to_delete.append(all_docs['ids'][i])
            
            if ids_to_delete:
                # Delete the documents
                self.collection.delete(ids=ids_to_delete)
                print(f"Deleted {len(ids_to_delete)} chunks for document: {filename}")
                
                # Also try to delete the file from disk
                file_path = f"./data/uploads/{filename}"
                if os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"Deleted file from disk: {file_path}")
                
                return True
            
            return False
            
        except Exception as e:
            print(f"Error deleting document {filename}: {e}")
            return False
    
    async def get_all_documents(self) -> List[Dict[str, Any]]:
        """Get list of all documents in the knowledge base"""
        try:
            # Get all documents
            all_docs = self.collection.get()
            
            if not all_docs['metadatas']:
                return []
            
            # Group by filename to get unique documents
            documents = {}
            for metadata in all_docs['metadatas']:
                filename = metadata.get('filename', 'Unknown')
                if filename not in documents:
                    documents[filename] = {
                        'filename': filename,
                        'created_at': metadata.get('created_at', ''),
                        'chunk_count': 0
                    }
                documents[filename]['chunk_count'] += 1
            
            return list(documents.values())
            
        except Exception as e:
            print(f"Error getting documents: {e}")
            return []