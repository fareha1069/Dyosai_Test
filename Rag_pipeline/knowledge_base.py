import glob
from langchain_community.document_loaders import PyPDFLoader, UnstructuredMarkdownLoader
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()
import os

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in .env")

#STEP 1: Load and split documents
def load_markdown_documents(folder_path):
    # List all .md files in the folder
    md_files = glob.glob(f"{folder_path}/*.md")

    # Load and concatenate all documents
    documents = []
    for file_path in md_files:
        loader = UnstructuredMarkdownLoader(file_path)
        documents.extend(loader.load())

    # Split the documents
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=200)
    docs = text_splitter.split_documents(documents)

    return docs


#STEP 2: Create vector store and embeddings
# Initialize vector store
def create_vector_store(docs):
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vector_store = Chroma.from_documents(docs, embedding=embeddings)
    return vector_store



#step 3: Setup RAG pipeline
def setup_rag_pipeline(vector_store):

    retriever = vector_store.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"score_threshold": 0.3, "k": 20}
    )

    model = GoogleGenerativeAI(model="gemini-2.5-flash")
    
    return retriever, model

def query_rag(retriever, model, query):
    retrieval_results = retriever.invoke(query)

    if not retrieval_results:
        return {"status": "UNSUPPORTED", "response": "I couldn't find enough relevant details in my knowledge base."}

    retrieved_text = "\n\n".join([doc.page_content for doc in retrieval_results])

    # Check if the retrieved text is ambiguous (e.g., too vague or unrelated)
    if "ambiguous" in retrieved_text.lower() or "not clear" in retrieved_text.lower():
        return {"status": "AMBIGUOUS", "response": "Your query is ambiguous. Could you please clarify?"}

    structured_prompt = f"""
    You are an AI assistant that provides clear, structured responses **strictly using the provided knowledge base**.

    **User Question:** {query}

    **Relevant Information:**
    {retrieved_text}

    **Instructions:**
    - Answer **only** using the provided knowledge base.
    - Provide a **step-by-step list** if applicable.
    - Use **bullet points or numbered lists** where necessary.
    - **Elaborate** on each step, making sure it's clear and informative.
    - If no relevant information is found, state: 'I couldn't find enough details in my sources.'
    - A human-readable answer
    - A structured decision output describing how the system handled the request'

    **Answer in this format:**
    1. **Step 1**: Explanation
    2. **Step 2**: Explanation
    3. **Step 3**: Explanation

    **Bullet Points Example:**
    * **Feature 1**: Explanation
    * **Feature 2**: Explanation

    **Final Answer:**
    """

    response = model.invoke(structured_prompt)

    return {"status": "SUCCESS", "response": response}


def classify_query(query):
    query_lower = query.lower()

    # TICKET_LOOKUP
    if "T-" in query or "ticket" in query_lower:
        return "TICKET_LOOKUP"

    # ACCOUNT_LOOKUP
    account_keywords = ["account", "customer", "renew", "contact", "company", "plan", "health score"]
    if any(keyword in query_lower for keyword in account_keywords):
        return "ACCOUNT_LOOKUP"

    # KNOWLEDGE_BASE
    kb_keywords = ["policy", "refund", "password", "hours", "how to", "what is"]
    if any(keyword in query_lower for keyword in kb_keywords):
        return "KNOWLEDGE_BASE"

    # AMBIGUOUS
    ambiguous_keywords = ["check that", "tell me about", "what’s the", "status", "details"]
    if any(keyword in query_lower for keyword in ambiguous_keywords):
        return "AMBIGUOUS"

    # UNSUPPORTED
    unsupported_keywords = ["hipaa", "weather", "ceo", "president", "stock price"]
    if any(keyword in query_lower for keyword in unsupported_keywords):
        return "UNSUPPORTED"

    # Default to KNOWLEDGE_BASE
    return "KNOWLEDGE_BASE"

#callin pipepline
data_path  = "data"

docs = load_markdown_documents(data_path)
vector_store = create_vector_store(docs)

# Setup RAG
retriever, rag_model = setup_rag_pipeline(vector_store)

user_query = "What is your refund policy?"

# print("Response without Implementation of RAG")
# print("-")

# model = GoogleGenerativeAI(  model="gemini-2.5-flash")
# print(model.invoke(user_query))


print("\nResponse with Implementation of RAG")
print("-")

response = query_rag(retriever, rag_model, user_query)
print(response)
