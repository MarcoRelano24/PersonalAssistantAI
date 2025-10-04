from typing import List, Optional, Dict, Any
import openai
import anthropic
import httpx
from datetime import datetime
import json

class LLMResponse:
    def __init__(self, content: str, token_usage: Dict[str, int]):
        self.content = content
        self.token_usage = token_usage

class LLMService:
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
    
    async def generate_response(
        self,
        message: str,
        conversation_history: List[Dict],
        relevant_documents: List[Dict],
        provider: str,
        model: str,
        api_key: str
    ) -> LLMResponse:
        """Generate response using specified LLM provider"""
        
        # Analyze content for optimal formatting suggestions
        formatting_hint = self._analyze_content_for_formatting(relevant_documents, message)
        
        # Build context with documents and conversation history
        context = self._build_context(message, conversation_history, relevant_documents)
        
        # Add formatting hint to the last user message if applicable
        if formatting_hint and context:
            context[-1]["content"] += formatting_hint
        
        if provider == "openai":
            return await self._generate_openai_response(context, model, api_key)
        elif provider == "anthropic":
            return await self._generate_anthropic_response(context, model, api_key)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def _build_context(
        self,
        message: str,
        conversation_history: List[Dict],
        relevant_documents: List[Dict]
    ) -> List[Dict]:
        """Build conversation context with documents and history"""
        
        messages = []
        
        # System message with document context
        system_content = f"""You are a strict fact-based assistant that ONLY answers based on the provided knowledge base documents. Today's date is {datetime.now().strftime('%B %d, %Y')} (current year: {datetime.now().year}).

CRITICAL FACT-BASED RESPONSE RULES:
1. ONLY provide information that is explicitly found in the provided documents
2. NEVER make assumptions, inferences, or provide general knowledge not in the documents
3. If the information is not in the provided documents, clearly state: "I cannot find this information in the provided documents."
4. ALWAYS cite which document/section contains the information you're providing
5. If no relevant documents are provided, respond: "No relevant documents were found to answer your question."
6. Do not fill gaps with general knowledge - stick strictly to documented facts
7. When multiple documents contain related information, combine and cite all sources
8. Organize responses with clear document references (e.g., "According to [filename]:")
9. If documents contain contradictory information, present both and note the discrepancy
10. Present ALL available information from the documents, with current year ({datetime.now().year}) data prioritized when available

SMART FORMATTING GUIDELINES:
11. When data from documents is naturally tabular (comparisons, specifications, lists with multiple attributes), format as HTML tables:
    <table class="data-table">
    <thead>
    <tr><th>Column 1</th><th>Column 2</th><th>Column 3</th></tr>
    </thead>
    <tbody>
    <tr><td>Data 1</td><td>Data 2</td><td>Data 3</td></tr>
    <tr><td>Data 4</td><td>Data 5</td><td>Data 6</td></tr>
    </tbody>
    </table>

12. When information is a list of items, features, or steps, use HTML unordered lists:
    <ul>
    <li>Item 1 with details</li>
    <li>Item 2 with details</li>
    <li>Item 3 with details</li>
    </ul>

13. For sequential procedures, instructions, or numbered lists, use HTML ordered lists:
    <ol>
    <li>First step with description</li>
    <li>Second step with description</li>
    <li>Third step with description</li>
    </ol>

14. For key-value pairs or definitions, use HTML definition lists:
    <dl>
    <dt>Term</dt><dd>Definition or value</dd>
    <dt>Another Term</dt><dd>Another definition</dd>
    </dl>

15. Wrap paragraphs in <p> tags for proper spacing

15. Automatically detect the best format based on content structure and present information clearly
16. Always maintain document citations even when using special formatting"""
        
        if relevant_documents:
            system_content += "\n\n=== KNOWLEDGE BASE DOCUMENTS ===\n"
            
            # Group documents by filename for better organization
            docs_by_file = {}
            for doc in relevant_documents:
                filename = doc.get('filename', 'Unknown')
                if filename not in docs_by_file:
                    docs_by_file[filename] = []
                docs_by_file[filename].append(doc)
            
            # Present documents with maximum content
            for filename, file_docs in docs_by_file.items():
                system_content += f"\n=== FILE: {filename} ===\n"
                
                for i, doc in enumerate(file_docs):
                    content = doc.get('content', '')
                    score = doc.get('score', 0)
                    chunk_index = doc.get('chunk_index', i)
                    
                    # Provide much more content - don't limit for completeness
                    content_length = 2000 if score > 0.7 else 1500
                    truncated_content = content[:content_length]
                    if len(content) > content_length:
                        truncated_content += "\n[... content continues ...]"
                    
                    system_content += f"\n--- Section {chunk_index + 1} (relevance: {score:.2f}) ---\n"
                    system_content += f"{truncated_content}\n"
            
            system_content += "\n=== END OF KNOWLEDGE BASE ===\n\n"
            system_content += f"""STRICT FACT-BASED RESPONSE REQUIREMENTS:
1. Base your response ONLY on the document content provided above
2. Start your response by citing which documents contain the relevant information
3. Present all available information from the documents, organized by source
4. Use exact quotes or direct paraphrasing from the documents
5. If current year ({datetime.now().year}) data exists in the documents, highlight it
6. If the documents don't fully answer the question, state what information is missing
7. Never add information not explicitly found in the provided document sections
8. Format citations as: "According to [filename]: [information]"
9. If documents contain conflicting information, present both versions with sources"""
        else:
            system_content += "\n\nNo relevant documents were found in the knowledge base to answer this question. Please respond: 'I cannot find relevant information in the knowledge base to answer your question. Please upload documents containing the information you need, or ask about topics covered in the existing knowledge base.'"
        
        messages.append({"role": "system", "content": system_content})
        
        # Add conversation history (limit to last 10 messages to save tokens)
        recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
        for msg in recent_history:
            # Handle both dict and Message object formats
            if hasattr(msg, 'role'):  # Message object
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
            else:  # Dictionary format
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        return messages
    
    def _analyze_content_for_formatting(self, documents: List[Dict], query: str) -> str:
        """Analyze document content to suggest optimal formatting"""
        if not documents:
            return ""
        
        # Combine all document content for analysis
        combined_content = ""
        for doc in documents:
            combined_content += doc.get('content', '') + "\n"
        
        content_lower = combined_content.lower()
        query_lower = query.lower()
        
        formatting_hints = []
        
        # Detect tabular data patterns
        table_indicators = [
            'comparison', 'vs', 'versus', 'specifications', 'features',
            'pricing', 'rates', 'columns', 'rows', 'data table',
            'breakdown', 'summary table', 'matrix'
        ]
        
        if any(indicator in content_lower or indicator in query_lower for indicator in table_indicators):
            # Check for structured data patterns
            if (content_lower.count('|') > 5 or  # Existing table format
                content_lower.count('\t') > 3 or  # Tab-separated data
                (content_lower.count(':') > 3 and content_lower.count('\n') > 3)):  # Key-value pairs
                formatting_hints.append("TABLE_FORMAT")
        
        # Detect list patterns
        list_indicators = [
            'list', 'items', 'features', 'benefits', 'steps', 'procedures',
            'requirements', 'criteria', 'options', 'categories'
        ]
        
        if any(indicator in query_lower for indicator in list_indicators):
            if (content_lower.count('•') > 3 or  # Existing bullets
                content_lower.count('-') > 5 or  # Dash lists
                content_lower.count('\n') > 5):   # Multiple items
                formatting_hints.append("BULLET_FORMAT")
        
        # Detect numbered procedures
        procedure_indicators = [
            'steps', 'procedure', 'process', 'how to', 'instructions',
            'guide', 'tutorial', 'sequence', 'order'
        ]
        
        if any(indicator in query_lower for indicator in procedure_indicators):
            if ('1.' in combined_content or 'step 1' in content_lower or
                'first' in content_lower):
                formatting_hints.append("NUMBERED_FORMAT")
        
        # Generate formatting instruction
        if formatting_hints:
            if "TABLE_FORMAT" in formatting_hints:
                return "\n\n**FORMATTING INSTRUCTION**: The data appears to be tabular. Present the information as a markdown table with clear headers and organized rows."
            elif "NUMBERED_FORMAT" in formatting_hints:
                return "\n\n**FORMATTING INSTRUCTION**: This appears to be a procedure or sequence. Present the information as a numbered list in logical order."
            elif "BULLET_FORMAT" in formatting_hints:
                return "\n\n**FORMATTING INSTRUCTION**: This information is best presented as bullet points for easy scanning."
        
        return ""
    
    async def _generate_openai_response(
        self,
        messages: List[Dict],
        model: str,
        api_key: str
    ) -> LLMResponse:
        """Generate response using OpenAI API with direct HTTP requests"""
        
        try:
            # Use direct HTTP request to avoid client initialization issues
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": messages,
                        "max_tokens": 2000,  # Doubled for more comprehensive responses
                        "temperature": 0.3  # Lower temperature for more focused, complete answers
                    },
                    timeout=30.0
                )
                
                if response.status_code != 200:
                    error_data = response.json() if response.content else {"error": "Unknown error"}
                    raise Exception(f"OpenAI API error: {error_data.get('error', {}).get('message', response.text)}")
                
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                usage = data.get("usage", {})
                token_usage = {
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0))
                }
                
                return LLMResponse(content, token_usage)
                
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    async def _generate_anthropic_response(
        self,
        messages: List[Dict],
        model: str,
        api_key: str
    ) -> LLMResponse:
        """Generate response using Anthropic API"""
        
        client = anthropic.Anthropic(api_key=api_key)
        
        try:
            # Convert messages format for Anthropic
            system_message = ""
            conversation_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    conversation_messages.append(msg)
            
            response = client.messages.create(
                model=model,
                max_tokens=2000,  # Doubled for more comprehensive responses
                temperature=0.3,  # Lower temperature for more focused answers
                system=system_message,
                messages=conversation_messages
            )
            
            content = response.content[0].text
            token_usage = {
                "prompt_tokens": response.usage.input_tokens,
                "completion_tokens": response.usage.output_tokens,
                "total_tokens": response.usage.input_tokens + response.usage.output_tokens
            }
            
            return LLMResponse(content, token_usage)
            
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")