"""
RAG (Retrieval-Augmented Generation) Pipeline
Combines document retrieval with generative AI
"""
import os
from typing import List, Dict, Optional
from pathlib import Path
import logging

# Vector Store
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# LLM Integration
from langchain_openai import ChatOpenAI
from langchain_community.llms import HuggingFaceHub
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

from config import (
    KNOWLEDGE_BASE_DIR,
    VECTOR_DB_PATH,
    EMBEDDING_MODEL,
    OPENAI_API_KEY,
    RETRIEVAL_TOP_K,
    SIMILARITY_THRESHOLD,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
    LLM_MODEL
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGPipeline:
    """RAG Pipeline for retrieval and generation"""

    def __init__(self):
        self.embeddings = None
        self.vector_store = None
        self.llm = None
        self.qa_chain = None
        self.initialized = False

    def initialize(self):
        """Initialize the RAG pipeline"""
        try:
            logger.info("Initializing RAG Pipeline...")

            # Initialize embeddings
            logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
            self.embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'}
            )

            # Load or create vector store
            self._load_or_create_vector_store()

            # Initialize LLM
            self._initialize_llm()

            # Create QA chain
            self._create_qa_chain()

            self.initialized = True
            logger.info("✅ RAG Pipeline initialized successfully!")

        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG Pipeline: {e}")
            raise

    def _load_or_create_vector_store(self):
        """Load existing vector store or create new one"""
        vector_store_path = Path(VECTOR_DB_PATH)

        if vector_store_path.exists() and (vector_store_path / "index.faiss").exists():
            logger.info("Loading existing vector store...")
            self.vector_store = FAISS.load_local(
                str(vector_store_path),
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        else:
            logger.info("Creating new vector store from knowledge base...")
            documents = self._load_knowledge_base()
            self.vector_store = FAISS.from_documents(documents, self.embeddings)

            # Save vector store
            vector_store_path.mkdir(parents=True, exist_ok=True)
            self.vector_store.save_local(str(vector_store_path))
            logger.info(f"Vector store saved to {vector_store_path}")

    def _load_knowledge_base(self) -> List[Document]:
        """Load documents from knowledge base directory"""
        documents = []
        kb_path = Path(KNOWLEDGE_BASE_DIR)

        if not kb_path.exists():
            logger.warning(f"Knowledge base directory not found: {kb_path}")
            return documents

        # Load all text files
        for file_path in kb_path.glob("*.txt"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Split into chunks
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=500,
                    chunk_overlap=50,
                    length_function=len
                )
                chunks = text_splitter.split_text(content)

                # Create documents with metadata
                for chunk in chunks:
                    doc = Document(
                        page_content=chunk,
                        metadata={"source": file_path.name}
                    )
                    documents.append(doc)

                logger.info(f"Loaded {len(chunks)} chunks from {file_path.name}")

            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")

        logger.info(f"Total documents loaded: {len(documents)}")
        return documents

    def _initialize_llm(self):
        """Initialize the LLM (OpenAI or HuggingFace)"""
        try:
            if OPENAI_API_KEY:
                logger.info(f"Initializing OpenAI LLM: {LLM_MODEL}")
                self.llm = ChatOpenAI(
                    model_name=LLM_MODEL,
                    temperature=LLM_TEMPERATURE,
                    max_tokens=LLM_MAX_TOKENS,
                    openai_api_key=OPENAI_API_KEY
                )
            else:
                # Fallback to HuggingFace (free tier)
                logger.info("OpenAI API key not found. Using HuggingFace model...")
                # Using a smaller model for free tier
                self.llm = HuggingFaceHub(
                    repo_id="google/flan-t5-base",
                    model_kwargs={"temperature": LLM_TEMPERATURE, "max_length": LLM_MAX_TOKENS}
                )
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            raise

    def _create_qa_chain(self):
        """Create the question-answering chain"""
        # Custom prompt template
        template = """You are a helpful customer support assistant for an e-commerce platform.
Use the following context to answer the user's question. If you cannot find the answer in the context,
say so politely and suggest contacting human support.

Context: {context}

Question: {question}

Helpful Answer:"""

        prompt = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(
                search_kwargs={"k": RETRIEVAL_TOP_K}
            ),
            return_source_documents=True,
            chain_type_kwargs={"prompt": prompt}
        )

    def retrieve_context(self, query: str) -> List[Dict]:
        """Retrieve relevant documents for a query"""
        if not self.vector_store:
            return []

        try:
            # Perform similarity search
            docs = self.vector_store.similarity_search_with_score(
                query,
                k=RETRIEVAL_TOP_K
            )

            results = []
            for doc, score in docs:
                if score >= SIMILARITY_THRESHOLD:
                    results.append({
                        "content": doc.page_content,
                        "score": score,
                        "source": doc.metadata.get("source", "")
                    })

            logger.info(f"Retrieved {len(results)} relevant documents for query: {query[:50]}...")
            return results

        except Exception as e:
            logger.error(f"Error retrieving context for query '{query}': {e}")
            return []

    def generate_response(self, query: str, context: str = "", db_data: Optional[Dict] = None) -> Dict:
        """Generate a response using the QA chain"""
        if not self.qa_chain:
            return {
                "answer": "I'm sorry, but I'm not properly initialized. Please contact support.",
                "sources": []
            }

        try:
            # Combine context and query
            full_query = f"{context}\n\nQuestion: {query}" if context else query

            # Add database data if available
            if db_data:
                context += f"\n\nDatabase Information: {db_data}"

            # Generate response
            result = self.qa_chain({"query": full_query})

            # Extract sources
            sources = []
            if hasattr(result, 'source_documents') and result.source_documents:
                sources = [doc.metadata.get("source", "") for doc in result.source_documents]

            return {
                "answer": result["result"],
                "sources": sources
            }

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {
                "answer": "I apologize, but I'm having trouble generating a response. Please contact our support team.",
                "sources": []
            }


# Global RAG pipeline instance
_rag_pipeline = None

def get_rag_pipeline() -> RAGPipeline:
    """Get or create the global RAG pipeline instance"""
    global _rag_pipeline
    if _rag_pipeline is None or not _rag_pipeline.initialized:
        _rag_pipeline = RAGPipeline()
        _rag_pipeline.initialize()
    return _rag_pipeline
