# Import core LlamaIndex components
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    Settings,
    StorageContext,
    load_index_from_storage,
    SummaryIndex,
    ServiceContext
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.postprocessor import SentenceTransformerRerank
from llama_index.core.schema import TextNode
from llama_index.core.response_synthesizers import get_response_synthesizer
from llama_index.core.callbacks import CallbackManager, LlamaDebugHandler

# Import embedding and LLM components
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.gemini import Gemini

# Import other utility libraries
import os
import sys
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import config
import asyncio

# Import for backward compatibility
# import faiss
from sentence_transformers import SentenceTransformer

# Configure debug handler for visibility into retrieval process
llama_debug = LlamaDebugHandler(print_trace_on_end=True)
callback_manager = CallbackManager([llama_debug])

# Configure global settings with embeddings and LLM
llm = Gemini(api_key=config.GOOGLE_API_KEY, model_name="gemini-2.5-flash")
embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

# Configure settings
from llama_index.core.settings import Settings
Settings.llm = llm
Settings.embed_model = embed_model
Settings.callback_manager = callback_manager

# Global variables to store RAG components for reuse
_INDEX_STORAGE_PATH = "./index_storage"
_RAG_COMPONENTS = None

# Import for googleapiclient that may be needed for Gemini
try:
    import google.generativeai as genai
    # Configure Google Generative AI
    genai.configure(api_key=config.GOOGLE_API_KEY)
except ImportError:
    print("Warning: google.generativeai not available")

# Function to load and process documents
def load_and_process_documents(file_paths=None, directory_paths=None):
    """
    Load and process documents for RAG system.
    
    Args:
        file_paths: List of specific file paths to load
        directory_paths: List of directory paths to load all documents from
    
    Returns:
        List of processed nodes
    """
    print("📚 Loading and processing documents...")
    
    documents = []
    
    # Load from directories
    if directory_paths:
        for dir_path in directory_paths:
            if os.path.exists(dir_path):
                reader = SimpleDirectoryReader(dir_path)
                documents.extend(reader.load_data())
                print(f"✓ Loaded documents from directory: {dir_path}")
    
    # Load specific files
    if file_paths:
        for file_path in file_paths:
            if os.path.exists(file_path):
                file_type = Path(file_path).suffix.lower()
                try:
                    reader = SimpleDirectoryReader(input_files=[file_path])
                    documents.extend(reader.load_data())
                    print(f"✓ Loaded document: {file_path}")
                except Exception as e:
                    print(f"❌ Error loading {file_path}: {e}")
    
    if not documents:
        # Default to loading text files from the pdf directory
        default_dir = "./pdf"
        if os.path.exists(default_dir):
            reader = SimpleDirectoryReader(input_dir=default_dir, required_exts=[".txt", ".pdf"])
            documents.extend(reader.load_data())
            print(f"✓ Loaded default documents from {default_dir}")
    
    if not documents:
        raise ValueError("No documents found to process!")
    
    # Process documents using SentenceSplitter for more effective chunking
    sentence_splitter = SentenceSplitter(
        chunk_size=256,
        chunk_overlap=25
    )
    nodes = sentence_splitter.get_nodes_from_documents(documents)
    
    print(f"✓ Processed {len(nodes)} nodes from {len(documents)} documents")
    return nodes

# Create and configure the RAG system
def create_rag_system(nodes=None, rebuild=False):
    """
    Create or load a RAG system with hybrid retrieval.
    
    Args:
        nodes: Pre-processed document nodes
        rebuild: Whether to rebuild the index from scratch
    
    Returns:
        Dictionary with RAG components
    """
    global _RAG_COMPONENTS
    
    # Return cached components if available and not rebuilding
    if _RAG_COMPONENTS is not None and not rebuild:
        print("📚 Using cached RAG components")
        return _RAG_COMPONENTS
    
    print("🔧 Creating RAG system...")
    
    # Load existing index if available and not rebuilding
    if os.path.exists(_INDEX_STORAGE_PATH) and not rebuild:
        try:
            print("🔄 Loading existing index...")
            storage_context = StorageContext.from_defaults(persist_dir=_INDEX_STORAGE_PATH)
            index = load_index_from_storage(storage_context)
            print("✓ Successfully loaded existing index")
        except Exception as e:
            print(f"❌ Error loading index: {e}")
            print("🔄 Will rebuild index from scratch")
            rebuild = True
    else:
        rebuild = True
    
    # Build new index if needed
    if rebuild:
        print("🔧 Building new index...")
        if nodes is None:
            nodes = load_and_process_documents()
        
        # Create vector index
        index = VectorStoreIndex(nodes)
        
        # Save index for future use
        index.storage_context.persist(persist_dir=_INDEX_STORAGE_PATH)
        print(f"✓ Index built and saved to {_INDEX_STORAGE_PATH}")
    
    # Create retriever with good configuration
    retriever = index.as_retriever(
        similarity_top_k=3
    )
    
    # Create reranker for improved retrieval precision
    reranker = SentenceTransformerRerank(
        model="cross-encoder/ms-marco-MiniLM-L-6-v2",
        top_n=5
    )
    
    # Configure response synthesizer with streaming support and custom prompt
    from llama_index.core.prompts import PromptTemplate
    
    # Create a custom prompt template that forces the LLM to use provided context
    custom_prompt_template = PromptTemplate(
        """You are a helpful assistant for Chitkara University admissions. You have access to comprehensive university information.

IMPORTANT INSTRUCTIONS:
1. The context below contains REAL university information that you MUST use to answer questions
2. NEVER say "information not available" or "context does not contain" if relevant information is present
3. Look carefully through ALL context sections for relevant details
4. If you see fees, eligibility, documents, or other information that answers the question, USE IT
5. Be specific and provide exact details from the context
6. Answer in a helpful, conversational tone as if you're an admissions counselor

Context Information:
{context_str}

Question: {query_str}

Based on the context above, provide a helpful and specific answer:"""
    )
    
    response_synthesizer = get_response_synthesizer(
        streaming=True,
        response_mode="tree_summarize",
        text_qa_template=custom_prompt_template
    )
    
    # Build query engine using the RetrieverQueryEngine class directly
    from llama_index.core.query_engine import RetrieverQueryEngine
    
    query_engine = RetrieverQueryEngine.from_args(
        retriever,
        response_synthesizer=response_synthesizer,
        node_postprocessors=[reranker]
    )
    
    # Store all components for reuse
    _RAG_COMPONENTS = {
        "index": index,
        "retriever": retriever,
        "reranker": reranker,
        "query_engine": query_engine
    }
    
    print("✓ RAG system created successfully")
    return _RAG_COMPONENTS

# Query the RAG system
def query_rag_system(query_text, conversation_context="", streaming=True):
    """
    Query the RAG system with a user question and conversation history.
    
    Args:
        query_text: User's question
        conversation_context: Previous conversation history
        streaming: Whether to stream the response
    
    Returns:
        Response string or streaming response object
    """
    # Ensure RAG system is initialized
    rag_components = create_rag_system()
    query_engine = rag_components["query_engine"]
    
    # Check for empty query
    if not query_text or not query_text.strip():
        return "Could you please provide a question?"
    
    print(f"🔍 Querying RAG system: {query_text}")
    
    # Use the original query - our custom system prompt will handle the instructions
    enhanced_prompt = query_text
    
    # Add conversation context if available
    if conversation_context:
        enhanced_prompt = f"Previous conversation:\n{conversation_context}\n\nCurrent question: {query_text}"
    
    # Print debug information
    print(f"🔍 Enhanced query with conversation context: {len(conversation_context) > 0}")
    
    # Execute query with timeout protection
    try:
        # Get the retrieved nodes to print data being sent to LLM
        retrieved_nodes = rag_components["retriever"].retrieve(enhanced_prompt)
        
        # Print ONLY the full content that's being passed to the LLM
        print("\n=== DATA BEING PASSED TO THE LLM ===")
        for node in retrieved_nodes:
            print(f"\n{node.get_content()}")
            print("=" * 80)
        
        start_time = datetime.now()
        response = query_engine.query(enhanced_prompt)
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        print(f"✓ Query completed in {duration:.2f} seconds")
        
        # Validate response
        if not response or str(response).strip() == "":
            return "I'm sorry, I couldn't generate a proper response. Could you please repeat your question?"
        
        # For streaming response, return the response object directly
        if streaming and hasattr(response, 'get_response'):
            return response
        
        # For non-streaming, get the string response
        response_text = str(response)
        return response_text
    
    except Exception as e:
        error_message = f"Error during RAG query: {str(e)}"
        print(f"❌ {error_message}")
        return "I'm having trouble processing your request right now. Could you please try again?"

# Function to setup and query the system
def setup_and_query(query_text, conversation_context="", rebuild_index=False):
    """
    Set up the RAG system and query it in one step.
    
    Args:
        query_text: User's question
        conversation_context: Previous conversation history
        rebuild_index: Whether to rebuild the index
        
    Returns:
        Response string
    """
    # Load documents and create RAG system if needed
    if rebuild_index or not os.path.exists(_INDEX_STORAGE_PATH):
        nodes = load_and_process_documents()
        rag_components = create_rag_system(nodes=nodes, rebuild=True)
    else:
        rag_components = create_rag_system(rebuild=False)
    
    # Query the system
    return query_rag_system(query_text, conversation_context)

# Main function for compatibility with existing code
def query_llm_with_data(translated_input, conversation_context, original_query=None, call_sid=None):
    """
    Function to query the LLM with translated input and conversation context.
    Uses the improved RAG system with streaming support.
    
    Args:
        translated_input (str): The user's translated query
        conversation_context (str): Context from previous conversation
        original_query (str): The original query before enhancement (for prompt)
        call_sid (str): The call ID to check if the call is still active
        
    Returns:
        str: The LLM response
    """
    print(f"🔍 Starting query_llm_with_data with input: '{translated_input}'")
    
    # Check if the call has been ended (if call_sid is provided)
    if call_sid:
        try:
            from config import call_states, state_manager
            # Try the state manager first (new code)
            if hasattr(state_manager, 'is_call_active'):
                if not state_manager.is_call_active(call_sid):
                    print(f"⚠️ Call {call_sid} no longer active, cancelling LLM request")
                    return "Call ended."
            # Fall back to checking call_states directly (old code)
            elif call_sid not in call_states:
                print(f"⚠️ Call {call_sid} no longer active, cancelling LLM request")
                return "Call ended."
        except ImportError:
            # If we can't import call_states, assume call is active
            pass
    
    # Use enhanced prompt if original_query is provided
    prompt_query = original_query if original_query else translated_input
    
    try:
        # Get retrieved documents and print only the content
        rag_components = create_rag_system()
        retrieved_docs = rag_components["retriever"].retrieve(translated_input)
        print("\n=== DATA BEING PASSED TO THE LLM ===")
        for doc in retrieved_docs:
            print(f"\n{doc.get_content()}")
            print("=" * 80)
            
        # Query the system
        response = setup_and_query(translated_input, conversation_context)
        
        if hasattr(response, 'get_response'):  # Handle streaming response
            response_text = str(response)
            print(f"🤖 RAG Response (streaming): {response_text[:100]}...")
            return response_text
        else:
            print(f"🤖 RAG Response: {response[:100]}...")
            return response
            
    except Exception as e:
        import traceback
        print(f"❌ Error in RAG query: {e}")
        traceback.print_exc()
        return "I'm having trouble processing your request right now. Could you please repeat your question?"

# Backward compatibility functions for old FAISS-based code

# Legacy function to get relevant documents
def get_relevant_documents(query_text, db=None, chunks=None):
    """
    Legacy function to search documents and return the relevant content.
    Uses the new RAG system but formats the output to match the old function.
    
    Args:
        query_text (str): The user's query text
        db: Legacy parameter (ignored)
        chunks: Legacy parameter (ignored)
    
    Returns:
        str: The formatted document content
    """
    print(f"🔍 Using new RAG system to retrieve documents for: '{query_text}'")
    
    try:
        # Initialize the RAG system
        rag_components = create_rag_system()
        
        # Get documents using retriever
        results = rag_components["retriever"].retrieve(query_text)
        
        # Process results
        all_node_ids = set()
        combined_nodes = []
        
        for node in results:
            if node.node_id not in all_node_ids:
                all_node_ids.add(node.node_id)
                combined_nodes.append(node)
        
        # Apply reranking to get the most relevant results
        reranked_nodes = rag_components["reranker"].postprocess_nodes(
            combined_nodes,
            query_str=query_text
        )
        
        # Format context from nodes (similar to old code)
        contexts = []
        print("\n=== DATA BEING PASSED TO THE LLM ===")
        for node in reranked_nodes[:3]:  # Limit to top 3 for conciseness
            content = node.get_content()
            contexts.append(content)
            print(f"\n{content}")
            print("=" * 80)
        
        # Format context
        context = "\n\n".join(contexts)
        
        return context
    except Exception as e:
        print(f"❌ Error retrieving relevant documents: {e}")
        return "No relevant information found."

# Legacy compatibility for old FAISS code
# This helps maintain compatibility with code that expects FAISS objects
class LegacyFAISSCompatibility:
    """
    A compatibility class that emulates the FAISS API for legacy code.
    """
    def __init__(self):
        self.rag_components = None
    
    def similarity_search_with_score(self, query, k=2):
        """Emulate FAISS similarity search with score"""
        # Ensure RAG system is initialized
        if self.rag_components is None:
            self.rag_components = create_rag_system()
        
        try:
            # Get results using retriever
            results = self.rag_components["retriever"].retrieve(query)
            
            # Convert to format expected by old code
            # In FAISS results were (doc, score) tuples where lower score is better
            formatted_results = []
            for i, node in enumerate(results[:k*2]):
                # Create a document with metadata and page_content
                doc = type('LegacyDocument', (), {
                    'metadata': {'chunk_id': i},
                    'page_content': node.get_content()
                })
                # Simulate FAISS score (lower is better, 0 to 1 range)
                # Simple heuristic: first results get better scores
                score = 0.1 + (i * 0.05)
                formatted_results.append((doc, score))
            
            return formatted_results
        except Exception as e:
            print(f"❌ Error in legacy compatibility layer: {e}")
            # Return an empty result on error
            return []

# Create a global instance of the legacy compatibility layer
db = LegacyFAISSCompatibility()

# Legacy function for smart_search
def smart_search(query, db, chunks, k=1):
    """
    Legacy compatibility function for the old smart_search.
    Uses the new RAG system but formats the output to match the old function.
    """
    print(f"\nSearching for: {query}")
    
    try:
        # Initialize the RAG system
        rag_components = create_rag_system()
        
        # Get documents using the retriever
        results = rag_components["retriever"].retrieve(query)
        
        # Deduplicate results
        all_node_ids = set()
        combined_nodes = []
        
        for node in results:
            if node.node_id not in all_node_ids:
                all_node_ids.add(node.node_id)
                combined_nodes.append(node)
        
        # Apply reranking
        reranked_nodes = rag_components["reranker"].postprocess_nodes(
            combined_nodes,
            query_str=query
        )
        
        # Convert to legacy document format
        filtered_results = []
        for i, node in enumerate(reranked_nodes[:k]):
            # Create a document with metadata and page_content
            doc = type('LegacyDocument', (), {
                'metadata': {'chunk_id': i},
                'page_content': node.get_content()
            })
            filtered_results.append(doc)
        
        # Debug output similar to old function
        if filtered_results:
            doc = filtered_results[0]
            preview = doc.page_content[:100] + "..." if len(doc.page_content) > 100 else doc.page_content
            print(f"Found relevant content (preview): {preview}")
        
        return filtered_results
    
    except Exception as e:
        print(f"❌ Error in legacy smart_search: {e}")
        # Return empty results on error
        return []

# Print information if script is run directly
if __name__ == "__main__":
    print("🔧 LlamaIndex-powered RAG System for Information Retrieval")
    print("This module provides enhanced RAG capabilities with hybrid retrieval")
    
    # Interactive testing mode
    print("\n📝 Interactive mode activated")
    print("Initializing the RAG system...")
    rag_components = create_rag_system()
    print("RAG system initialized successfully!")
    
    conversation_history = ""
    
    print("\nType 'exit' to quit, 'stream' to toggle streaming, 'docs' to test document retrieval, or your question to get an answer.")
    streaming_mode = True
    print(f"Streaming mode: {'ON' if streaming_mode else 'OFF'}")
    
    while True:
        user_input = input("\nYour question: ")
        
        if user_input.lower() == 'exit':
            print("Exiting the RAG system. Goodbye!")
            break
        
        if user_input.lower() == 'stream':
            streaming_mode = not streaming_mode
            print(f"Streaming mode: {'ON' if streaming_mode else 'OFF'}")
            continue
            
        if user_input.lower() == 'history':
            print("\nConversation History:")
            print(conversation_history)
            continue
            
        if user_input.lower() == 'docs':
            test_query = input("Enter query for retrieving documents: ")
            print("\nRetrieving relevant documents...")
            docs = get_relevant_documents(test_query)
            print(f"\nRetrieved content:\n{docs}")
            continue
        
        print("\nProcessing your question...")
        
        # Get response using the RAG system
        response = query_rag_system(user_input, conversation_history, streaming=streaming_mode)
        
        # For streaming responses, we need to get the text
        if hasattr(response, 'get_response'):
            response_text = str(response)
        else:
            response_text = response
        
        # Update conversation history
        if conversation_history:
            conversation_history += f"\nUser: {user_input}\nAssistant: {response_text}"
        else:
            conversation_history = f"User: {user_input}\nAssistant: {response_text}"
        
        if not streaming_mode:
            print(f"\nResponse: {response_text}")
        question_count = 1
        
        conversation_context = ""  # Initialize conversation_context
        conversation_history_list = []  # Use a list to store history items

        while True:
            try:
                user_query = input(f"\n[{question_count}] Ask a question (or press Enter to exit): ")
                if not user_query.strip():
                    print("Exiting.")
                    break
                
                print("🔍 Processing query...")
                response = query_llm_with_data(user_query, conversation_context)
                print("\n🤖 Answer:\n", response)
                
                # Store conversation for context
                conversation_history_list.append(user_query)
                conversation_history_list.append(response)
                
                # Keep only the last 3 exchanges for context
                if len(conversation_history_list) > 6:
                    conversation_history_list = conversation_history_list[-6:]
                
                # Format conversation context
                conversation_context = "\n\nPrevious exchanges:\n"
                for i in range(0, len(conversation_history_list), 2):
                    if i + 1 < len(conversation_history_list):
                        conversation_context += f"User asked: {conversation_history_list[i]}\n"
                        conversation_context += f"Assistant responded: {conversation_history_list[i+1]}\n\n"
                
                question_count += 1
                
            except KeyboardInterrupt:
                print("\nExiting.")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
    else:
        print("To use standalone, import and call query_llm_with_data() directly")
        print("Or run with --interactive flag for testing mode")
        print("Example: python simple_rag.py --interactive")
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")








# # Import core LlamaIndex components
# from llama_index.core import (
#     VectorStoreIndex,
#     SimpleDirectoryReader,
#     Settings,
#     StorageContext,
#     load_index_from_storage,
#     SummaryIndex,
#     ServiceContext
# )
# from llama_index.core.node_parser import SentenceSplitter
# from llama_index.core.postprocessor import SentenceTransformerRerank
# from llama_index.core.schema import TextNode
# from llama_index.core.response_synthesizers import get_response_synthesizer
# from llama_index.core.callbacks import CallbackManager, LlamaDebugHandler

# # Import embedding and LLM components
# from llama_index.embeddings.huggingface import HuggingFaceEmbedding
# from llama_index.llms.gemini import Gemini

# # Import other utility libraries
# import os
# import sys
# import json
# from datetime import datetime
# from typing import Dict, List, Any, Optional
# from pathlib import Path
# import config
# import asyncio

# # Import for backward compatibility
# # import faiss
# from sentence_transformers import SentenceTransformer

# # Configure debug handler for visibility into retrieval process
# llama_debug = LlamaDebugHandler(print_trace_on_end=True)
# callback_manager = CallbackManager([llama_debug])

# # Configure global settings with embeddings and LLM
# llm = Gemini(api_key=config.GOOGLE_API_KEY, model_name="gemini-2.5-flash")
# embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

# # Configure settings
# from llama_index.core.settings import Settings
# Settings.llm = llm
# Settings.embed_model = embed_model
# Settings.callback_manager = callback_manager

# # Global variables to store RAG components for reuse
# _INDEX_STORAGE_PATH = "./index_storage"
# _RAG_COMPONENTS = None

# # Import for googleapiclient that may be needed for Gemini
# try:
#     import google.generativeai as genai
#     # Configure Google Generative AI
#     genai.configure(api_key=config.GOOGLE_API_KEY)
# except ImportError:
#     print("Warning: google.generativeai not available")

# # Function to load and process documents
# def load_and_process_documents(file_paths=None, directory_paths=None):
#     """
#     Load and process documents for RAG system.
    
#     Args:
#         file_paths: List of specific file paths to load
#         directory_paths: List of directory paths to load all documents from
    
#     Returns:
#         List of processed nodes
#     """
#     print("📚 Loading and processing documents...")
    
#     documents = []
    
#     # Load from directories
#     if directory_paths:
#         for dir_path in directory_paths:
#             if os.path.exists(dir_path):
#                 reader = SimpleDirectoryReader(dir_path)
#                 documents.extend(reader.load_data())
#                 print(f"✓ Loaded documents from directory: {dir_path}")
    
#     # Load specific files
#     if file_paths:
#         for file_path in file_paths:
#             if os.path.exists(file_path):
#                 file_type = Path(file_path).suffix.lower()
#                 try:
#                     reader = SimpleDirectoryReader(input_files=[file_path])
#                     documents.extend(reader.load_data())
#                     print(f"✓ Loaded document: {file_path}")
#                 except Exception as e:
#                     print(f"❌ Error loading {file_path}: {e}")
    
#     if not documents:
#         # Default to loading text files from the pdf directory
#         default_dir = "./pdf"
#         if os.path.exists(default_dir):
#             reader = SimpleDirectoryReader(input_dir=default_dir, required_exts=[".txt", ".pdf"])
#             documents.extend(reader.load_data())
#             print(f"✓ Loaded default documents from {default_dir}")
    
#     if not documents:
#         raise ValueError("No documents found to process!")
    
#     # Process documents using SentenceSplitter for more effective chunking
#     sentence_splitter = SentenceSplitter(
#         chunk_size=256,
#         chunk_overlap=25
#     )
#     nodes = sentence_splitter.get_nodes_from_documents(documents)
    
#     print(f"✓ Processed {len(nodes)} nodes from {len(documents)} documents")
#     return nodes

# # Create and configure the RAG system
# def create_rag_system(nodes=None, rebuild=False):
#     """
#     Create or load a RAG system with hybrid retrieval.
    
#     Args:
#         nodes: Pre-processed document nodes
#         rebuild: Whether to rebuild the index from scratch
    
#     Returns:
#         Dictionary with RAG components
#     """
#     global _RAG_COMPONENTS
    
#     # Return cached components if available and not rebuilding
#     if _RAG_COMPONENTS is not None and not rebuild:
#         print("📚 Using cached RAG components")
#         return _RAG_COMPONENTS
    
#     print("🔧 Creating RAG system...")
    
#     # Load existing index if available and not rebuilding
#     if os.path.exists(_INDEX_STORAGE_PATH) and not rebuild:
#         try:
#             print("🔄 Loading existing index...")
#             storage_context = StorageContext.from_defaults(persist_dir=_INDEX_STORAGE_PATH)
#             index = load_index_from_storage(storage_context)
#             print("✓ Successfully loaded existing index")
#         except Exception as e:
#             print(f"❌ Error loading index: {e}")
#             print("🔄 Will rebuild index from scratch")
#             rebuild = True
#     else:
#         rebuild = True
    
#     # Build new index if needed
#     if rebuild:
#         print("🔧 Building new index...")
#         if nodes is None:
#             nodes = load_and_process_documents()
        
#         # Create vector index
#         index = VectorStoreIndex(nodes)
        
#         # Save index for future use
#         index.storage_context.persist(persist_dir=_INDEX_STORAGE_PATH)
#         print(f"✓ Index built and saved to {_INDEX_STORAGE_PATH}")
    
#     # Create retriever with good configuration
#     retriever = index.as_retriever(
#         similarity_top_k=3
#     )
    
#     # Create reranker for improved retrieval precision
#     reranker = SentenceTransformerRerank(
#         model="cross-encoder/ms-marco-MiniLM-L-6-v2",
#         top_n=5
#     )
    
#     # Configure response synthesizer with streaming support
#     response_synthesizer = get_response_synthesizer(
#         streaming=True,
#         response_mode="compact"
#     )
    
#     # Build query engine using the RetrieverQueryEngine class directly
#     from llama_index.core.query_engine import RetrieverQueryEngine
    
#     query_engine = RetrieverQueryEngine.from_args(
#         retriever,
#         response_synthesizer=response_synthesizer,
#         node_postprocessors=[reranker]
#     )
    
#     # Store all components for reuse
#     _RAG_COMPONENTS = {
#         "index": index,
#         "retriever": retriever,
#         "reranker": reranker,
#         "query_engine": query_engine
#     }
    
#     print("✓ RAG system created successfully")
#     return _RAG_COMPONENTS

# # Query the RAG system
# def query_rag_system(query_text, conversation_context="", streaming=True):
#     """
#     Query the RAG system with a user question and conversation history.
    
#     Args:
#         query_text: User's question
#         conversation_context: Previous conversation history
#         streaming: Whether to stream the response
    
#     Returns:
#         Response string or streaming response object
#     """
#     # Ensure RAG system is initialized
#     rag_components = create_rag_system()
#     query_engine = rag_components["query_engine"]
    
#     # Check for empty query
#     if not query_text or not query_text.strip():
#         return "Could you please provide a question?"
    
#     print(f"🔍 Querying RAG system: {query_text}")
    
#     # Construct enhanced prompt with conversation context
#     if conversation_context:
#         enhanced_prompt = f"""
#         Consider the following conversation history:
#         {conversation_context}
        
#         Now please answer this question: {query_text}
        
#         Keep your response focused on answering the question accurately and concisely based on the document content.
#         If the question refers to something mentioned in previous conversation, please take that into account.
#         """
#     else:
#         enhanced_prompt = query_text
    
#     # Print debug information
#     print(f"🔍 Enhanced query with conversation context: {len(conversation_context) > 0}")
    
#     # Execute query with timeout protection
#     try:
#         # Get the retrieved nodes to print data being sent to LLM
#         retrieved_nodes = rag_components["retriever"].retrieve(enhanced_prompt)
        
#         # Print ONLY the full content that's being passed to the LLM
#         print("\n=== DATA BEING PASSED TO THE LLM ===")
#         for node in retrieved_nodes:
#             print(f"\n{node.get_content()}")
#             print("=" * 80)
        
#         start_time = datetime.now()
#         response = query_engine.query(enhanced_prompt)
#         end_time = datetime.now()
#         duration = (end_time - start_time).total_seconds()
#         print(f"✓ Query completed in {duration:.2f} seconds")
        
#         # For streaming response, return the response object directly
#         if streaming and hasattr(response, 'get_response'):
#             return response
        
#         # For non-streaming, get the string response
#         response_text = str(response)
#         return response_text
    
#     except Exception as e:
#         error_message = f"Error during RAG query: {str(e)}"
#         print(f"❌ {error_message}")
#         return "I'm having trouble processing your request right now. Could you please try again?"

# # Function to setup and query the system
# def setup_and_query(query_text, conversation_context="", rebuild_index=False):
#     """
#     Set up the RAG system and query it in one step.
    
#     Args:
#         query_text: User's question
#         conversation_context: Previous conversation history
#         rebuild_index: Whether to rebuild the index
        
#     Returns:
#         Response string
#     """
#     # Load documents and create RAG system if needed
#     if rebuild_index or not os.path.exists(_INDEX_STORAGE_PATH):
#         nodes = load_and_process_documents()
#         rag_components = create_rag_system(nodes=nodes, rebuild=True)
#     else:
#         rag_components = create_rag_system(rebuild=False)
    
#     # Query the system
#     return query_rag_system(query_text, conversation_context)

# # Main function for compatibility with existing code
# def query_llm_with_data(translated_input, conversation_context, original_query=None, call_sid=None):
#     """
#     Function to query the LLM with translated input and conversation context.
#     Uses the improved RAG system with streaming support.
    
#     Args:
#         translated_input (str): The user's translated query
#         conversation_context (str): Context from previous conversation
#         original_query (str): The original query before enhancement (for prompt)
#         call_sid (str): The call ID to check if the call is still active
        
#     Returns:
#         str: The LLM response
#     """
#     print(f"🔍 Starting query_llm_with_data with input: '{translated_input}'")
    
#     # Check if the call has been ended (if call_sid is provided)
#     if call_sid:
#         try:
#             from config import call_states, state_manager
#             # Try the state manager first (new code)
#             if hasattr(state_manager, 'is_call_active'):
#                 if not state_manager.is_call_active(call_sid):
#                     print(f"⚠️ Call {call_sid} no longer active, cancelling LLM request")
#                     return "Call ended."
#             # Fall back to checking call_states directly (old code)
#             elif call_sid not in call_states:
#                 print(f"⚠️ Call {call_sid} no longer active, cancelling LLM request")
#                 return "Call ended."
#         except ImportError:
#             # If we can't import call_states, assume call is active
#             pass
    
#     # Use enhanced prompt if original_query is provided
#     prompt_query = original_query if original_query else translated_input
    
#     try:
#         # Get retrieved documents and print only the content
#         rag_components = create_rag_system()
#         retrieved_docs = rag_components["retriever"].retrieve(translated_input)
#         print("\n=== DATA BEING PASSED TO THE LLM ===")
#         for doc in retrieved_docs:
#             print(f"\n{doc.get_content()}")
#             print("=" * 80)
            
#         # Query the system
#         response = setup_and_query(translated_input, conversation_context)
        
#         if hasattr(response, 'get_response'):  # Handle streaming response
#             response_text = str(response)
#             print(f"🤖 RAG Response (streaming): {response_text[:100]}...")
#             return response_text
#         else:
#             print(f"🤖 RAG Response: {response[:100]}...")
#             return response
            
#     except Exception as e:
#         import traceback
#         print(f"❌ Error in RAG query: {e}")
#         traceback.print_exc()
#         return "I'm having trouble processing your request right now. Could you please repeat your question?"

# # Backward compatibility functions for old FAISS-based code

# # Legacy function to get relevant documents
# def get_relevant_documents(query_text, db=None, chunks=None):
#     """
#     Legacy function to search documents and return the relevant content.
#     Uses the new RAG system but formats the output to match the old function.
    
#     Args:
#         query_text (str): The user's query text
#         db: Legacy parameter (ignored)
#         chunks: Legacy parameter (ignored)
    
#     Returns:
#         str: The formatted document content
#     """
#     print(f"🔍 Using new RAG system to retrieve documents for: '{query_text}'")
    
#     try:
#         # Initialize the RAG system
#         rag_components = create_rag_system()
        
#         # Get documents using retriever
#         results = rag_components["retriever"].retrieve(query_text)
        
#         # Process results
#         all_node_ids = set()
#         combined_nodes = []
        
#         for node in results:
#             if node.node_id not in all_node_ids:
#                 all_node_ids.add(node.node_id)
#                 combined_nodes.append(node)
        
#         # Apply reranking to get the most relevant results
#         reranked_nodes = rag_components["reranker"].postprocess_nodes(
#             combined_nodes,
#             query_str=query_text
#         )
        
#         # Format context from nodes (similar to old code)
#         contexts = []
#         print("\n=== DATA BEING PASSED TO THE LLM ===")
#         for node in reranked_nodes[:3]:  # Limit to top 3 for conciseness
#             content = node.get_content()
#             contexts.append(content)
#             print(f"\n{content}")
#             print("=" * 80)
        
#         # Format context
#         context = "\n\n".join(contexts)
        
#         return context
#     except Exception as e:
#         print(f"❌ Error retrieving relevant documents: {e}")
#         return "No relevant information found."

# # Legacy compatibility for old FAISS code
# # This helps maintain compatibility with code that expects FAISS objects
# class LegacyFAISSCompatibility:
#     """
#     A compatibility class that emulates the FAISS API for legacy code.
#     """
#     def __init__(self):
#         self.rag_components = None
    
#     def similarity_search_with_score(self, query, k=2):
#         """Emulate FAISS similarity search with score"""
#         # Ensure RAG system is initialized
#         if self.rag_components is None:
#             self.rag_components = create_rag_system()
        
#         try:
#             # Get results using retriever
#             results = self.rag_components["retriever"].retrieve(query)
            
#             # Convert to format expected by old code
#             # In FAISS results were (doc, score) tuples where lower score is better
#             formatted_results = []
#             for i, node in enumerate(results[:k*2]):
#                 # Create a document with metadata and page_content
#                 doc = type('LegacyDocument', (), {
#                     'metadata': {'chunk_id': i},
#                     'page_content': node.get_content()
#                 })
#                 # Simulate FAISS score (lower is better, 0 to 1 range)
#                 # Simple heuristic: first results get better scores
#                 score = 0.1 + (i * 0.05)
#                 formatted_results.append((doc, score))
            
#             return formatted_results
#         except Exception as e:
#             print(f"❌ Error in legacy compatibility layer: {e}")
#             # Return an empty result on error
#             return []

# # Create a global instance of the legacy compatibility layer
# db = LegacyFAISSCompatibility()

# # Legacy function for smart_search
# def smart_search(query, db, chunks, k=1):
#     """
#     Legacy compatibility function for the old smart_search.
#     Uses the new RAG system but formats the output to match the old function.
#     """
#     print(f"\nSearching for: {query}")
    
#     try:
#         # Initialize the RAG system
#         rag_components = create_rag_system()
        
#         # Get documents using the retriever
#         results = rag_components["retriever"].retrieve(query)
        
#         # Deduplicate results
#         all_node_ids = set()
#         combined_nodes = []
        
#         for node in results:
#             if node.node_id not in all_node_ids:
#                 all_node_ids.add(node.node_id)
#                 combined_nodes.append(node)
        
#         # Apply reranking
#         reranked_nodes = rag_components["reranker"].postprocess_nodes(
#             combined_nodes,
#             query_str=query
#         )
        
#         # Convert to legacy document format
#         filtered_results = []
#         for i, node in enumerate(reranked_nodes[:k]):
#             # Create a document with metadata and page_content
#             doc = type('LegacyDocument', (), {
#                 'metadata': {'chunk_id': i},
#                 'page_content': node.get_content()
#             })
#             filtered_results.append(doc)
        
#         # Debug output similar to old function
#         if filtered_results:
#             doc = filtered_results[0]
#             preview = doc.page_content[:100] + "..." if len(doc.page_content) > 100 else doc.page_content
#             print(f"Found relevant content (preview): {preview}")
        
#         return filtered_results
    
#     except Exception as e:
#         print(f"❌ Error in legacy smart_search: {e}")
#         # Return empty results on error
#         return []

# # Print information if script is run directly
# if __name__ == "__main__":
#     print("🔧 LlamaIndex-powered RAG System for Information Retrieval")
#     print("This module provides enhanced RAG capabilities with hybrid retrieval")
    
#     # Interactive testing mode
#     print("\n📝 Interactive mode activated")
#     print("Initializing the RAG system...")
#     rag_components = create_rag_system()
#     print("RAG system initialized successfully!")
    
#     conversation_history = ""
    
#     print("\nType 'exit' to quit, 'stream' to toggle streaming, 'docs' to test document retrieval, or your question to get an answer.")
#     streaming_mode = True
#     print(f"Streaming mode: {'ON' if streaming_mode else 'OFF'}")
    
#     while True:
#         user_input = input("\nYour question: ")
        
#         if user_input.lower() == 'exit':
#             print("Exiting the RAG system. Goodbye!")
#             break
        
#         if user_input.lower() == 'stream':
#             streaming_mode = not streaming_mode
#             print(f"Streaming mode: {'ON' if streaming_mode else 'OFF'}")
#             continue
            
#         if user_input.lower() == 'history':
#             print("\nConversation History:")
#             print(conversation_history)
#             continue
            
#         if user_input.lower() == 'docs':
#             test_query = input("Enter query for retrieving documents: ")
#             print("\nRetrieving relevant documents...")
#             docs = get_relevant_documents(test_query)
#             print(f"\nRetrieved content:\n{docs}")
#             continue
        
#         print("\nProcessing your question...")
        
#         # Get response using the RAG system
#         response = query_rag_system(user_input, conversation_history, streaming=streaming_mode)
        
#         # For streaming responses, we need to get the text
#         if hasattr(response, 'get_response'):
#             response_text = str(response)
#         else:
#             response_text = response
        
#         # Update conversation history
#         if conversation_history:
#             conversation_history += f"\nUser: {user_input}\nAssistant: {response_text}"
#         else:
#             conversation_history = f"User: {user_input}\nAssistant: {response_text}"
        
#         if not streaming_mode:
#             print(f"\nResponse: {response_text}")
#         question_count = 1
        
#         conversation_context = ""  # Initialize conversation_context
#         conversation_history_list = []  # Use a list to store history items

#         while True:
#             try:
#                 user_query = input(f"\n[{question_count}] Ask a question (or press Enter to exit): ")
#                 if not user_query.strip():
#                     print("Exiting.")
#                     break
                
#                 print("🔍 Processing query...")
#                 response = query_llm_with_data(user_query, conversation_context)
#                 print("\n🤖 Answer:\n", response)
                
#                 # Store conversation for context
#                 conversation_history_list.append(user_query)
#                 conversation_history_list.append(response)
                
#                 # Keep only the last 3 exchanges for context
#                 if len(conversation_history_list) > 6:
#                     conversation_history_list = conversation_history_list[-6:]
                
#                 # Format conversation context
#                 conversation_context = "\n\nPrevious exchanges:\n"
#                 for i in range(0, len(conversation_history_list), 2):
#                     if i + 1 < len(conversation_history_list):
#                         conversation_context += f"User asked: {conversation_history_list[i]}\n"
#                         conversation_context += f"Assistant responded: {conversation_history_list[i+1]}\n\n"
                
#                 question_count += 1
                
#             except KeyboardInterrupt:
#                 print("\nExiting.")
#                 break
#             except Exception as e:
#                 print(f"\n❌ Error: {e}")
#     else:
#         print("To use standalone, import and call query_llm_with_data() directly")
#         print("Or run with --interactive flag for testing mode")
#         print("Example: python simple_rag.py --interactive")
# Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")