from langchain_community.document_loaders import TextLoader, PyPDFLoader, CSVLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter, MarkdownHeaderTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
import os
import sys


# Load precomputed FAISS index
embeddings = SentenceTransformerEmbeddings(model_name="all-mpnet-base-v2")
db = FAISS.load_local("faiss_index",embeddings, allow_dangerous_deserialization=True)

# 6. Smart search function that only returns the most relevant content

###########3
def smart_search(query, db, chunks, k=1):
    """
    Precision-focused search that returns only the most relevant content
    for the query without manual keywords.
    """
    print(f"\nSearching for: {query}")
    
    # Step 1: Get initial results via semantic search
    # Using a higher k initially to find more potential matches
    initial_results = db.similarity_search_with_score(query, k=k*2)
    
    # Step 2: Filter results by relevance score
    # Only keep results with good similarity scores (lower is better)
    filtered_results = []
    for doc, score in initial_results:
        # Add more relevant results (those with lower scores)
        # The threshold is automatically adjusted based on the best score
        best_score = initial_results[0][1] if initial_results else 1.0
        threshold = min(0.35, best_score * 1.5)  # Dynamic threshold
        
        if score <= threshold:
            filtered_results.append(doc)
    
    # Step 3: Check if we have enough results, if not, get more
    if len(filtered_results) < k:
        # Fall back to just using top k results from semantic search
        filtered_results = [doc for doc, _ in initial_results[:k]]
    
    # Step 4: Check if any result contains exactly what we're looking for
    query_terms = query.lower().split()
    program_info_found = False
    
    # Look for explicit mentions of the program in the query
    for doc in filtered_results:
        content = doc.page_content.lower()
        # Check if most query terms appear in the document
        matched_terms = sum(1 for term in query_terms if term in content)
        if matched_terms >= min(3, len(query_terms)):
            program_info_found = True
            break
    
    # If we don't find a strong match, look for context in neighboring chunks
    if not program_info_found and filtered_results:
        # Get the chunk IDs of the results
        result_ids = [doc.metadata.get("chunk_id", -1) for doc in filtered_results]
        retrieved_content = set(doc.page_content for doc in filtered_results)
        
        # Only add 1-2 neighboring chunks if we didn't find a good match already
        for chunk_id in result_ids:
            # Look for neighbors (one before and one after)
            for neighbor_id in [chunk_id - 1, chunk_id + 1]:
                if 0 <= neighbor_id < len(chunks):
                    neighbor = chunks[neighbor_id]
                    # Only add if not already in results
                    if neighbor.page_content not in retrieved_content:
                        filtered_results.append(neighbor)
                        retrieved_content.add(neighbor.page_content)
                        # Only add up to k neighbors total
                        if len(filtered_results) >= k + 2:
                            break
    
    # Show preview of results for debugging
    if filtered_results:
        for doc in filtered_results[:1]:  # Just show the top result
            preview = doc.page_content[:100] + "..." if len(doc.page_content) > 100 else doc.page_content
            print(f"Found relevant content (preview): {preview}")
    print(filtered_results)
    return filtered_results
#return krdega

# 7. Set up LLM

# Import the Gemini API key from config.py
import config
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=config.GOOGLE_API_KEY
)

# 8. Create a prompt focused on answering precisely with minimal token usage
prompt = PromptTemplate(
    template="""You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked:
Context:
{context}

Question: {question}
Instructions:
1. For fee questions: Provide ONLY the exact fee structure for the specific program mentioned and the elibility criteria..only when if it is asked about the fees..if not asked about the fees..dont tell about the fees
2. Include semester-wise breakdown and any special charges
3. the answer should not be very large nor be very small make it concise so that the user can understand
4. if the asked query is not in the data thn answer the user properly based on the data availbale online and the data given

Answer:""",
    input_variables=["context", "question"]
)

# Define a function to query LLM with data from document search
###########2
def query_with_document_search(query_text, db, chunks=None):
    """
    Function to search documents and query the LLM with the search results.
    
    Args:
        query_text (str): The user's query text
        db (FAISS): The FAISS index
        chunks (list): Optional list of document chunks
    
    Returns:
        str: The LLM response
    """
    if chunks is None:
        chunks = []
        
    # Find relevant content
    relevant_docs = smart_search(query_text, db, chunks, k=2)
    
    # Format context for LLM
    context = "\n\n".join([doc.page_content for doc in relevant_docs])
    
    # Get answer using the prompt template
    response = llm.invoke(prompt.format(context=context, question=query_text))
    return response.content

# 9. Main loop for questions - run indefinitely until call ends or user exits
# def run_interactive_mode():
#     """Run the interactive query mode indefinitely until exit"""
#     question_count = 1
#     while True:
#         user_query = input(f"[{question_count}] Ask a question about the university (or press Enter to exit): ")
#         if not user_query.strip():
#             print("Exiting.")
#             break
            
#         response_content = query_with_document_search(user_query, db)
#         print("\nAnswer:\n", response_content)
#         question_count += 1



#########1
def query_llm_with_data(translated_input, conversation_context):
    """
    Function to query the LLM with translated input and conversation context.
    
    Args:
        translated_input (str): The user's translated query
        conversation_context (str): Context from previous conversation
        
    Returns:
        str: The LLM response
    """
    # First search for relevant documents
    search_results = query_with_document_search(translated_input, db)
    
    # Combine the document search results with the conversation context
    enhanced_prompt = f"""
    You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
    {conversation_context}
    
    Based on our university information: {search_results}
    
    Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
    """

    # Query the LLM with enhanced context
    try:
        print(f"🔄 Querying LLM with enhanced prompt")
        response = llm.invoke(enhanced_prompt).content
        print(f"🤖 LLM Response: {response}")
        return response
    except Exception as e:
        print(f"❌ Error querying LLM: {e}")
        return "I'm having trouble processing your request right now. Could you please repeat your question?"

# Print information if script is run directly
if __name__ == "__main__":
    print("This module is designed to be imported by llm_handler.py")
    print("It provides RAG (Retrieval Augmented Generation) capabilities")
    print("To use standalone, import and call query_llm_with_data() directly")
