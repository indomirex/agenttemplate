import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import CharacterTextSplitter
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate

from langchain_community.document_loaders import UnstructuredPowerPointLoader

load_dotenv()

class RAGEngine:
    def __init__(self):
        # Using local HuggingFace embeddings (free and fast)
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.persist_directory = "./chroma_db"
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings,
            collection_name="training_docs"
        )
        
        # DeepSeek is OpenAI-compatible
        api_key = os.getenv("DEEPSEEK_API_KEY")
        self.llm = ChatOpenAI(
            model='deepseek-chat', 
            openai_api_key=api_key, 
            openai_api_base='https://api.deepseek.com',
            max_tokens=1024
        )

    def ingest_text(self, text: str):
        try:
            text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
            docs = text_splitter.create_documents([text])
            self.vectorstore.add_documents(docs)
        except Exception as e:
            print(f"DEBUG: Error in ingest_text: {str(e)}")
            raise e

    def ingest_powerpoint(self, file_path: str):
        """Ingest a PowerPoint file into the vector database."""
        try:
            print(f"Ingesting PowerPoint from: {file_path}")
            loader = UnstructuredPowerPointLoader(file_path)
            docs = loader.load()
            
            text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
            split_docs = text_splitter.split_documents(docs)
            
            self.vectorstore.add_documents(split_docs)
            print("Successfully ingested PowerPoint data.")
        except Exception as e:
            print(f"DEBUG: Error in ingest_powerpoint: {str(e)}")
            raise e

    def query(self, question: str):
        try:
            prompt_template = """Use the following pieces of context to answer the question at the end. 
            If you don't know the answer, just say that you don't know, don't try to make up an answer.
            Keep the answer concise and professional.

            {context}

            Question: {question}
            Helpful Answer:"""
            
            QA_CHAIN_PROMPT = PromptTemplate.from_template(prompt_template)
            
            qa_chain = RetrievalQA.from_chain_type(
                self.llm,
                retriever=self.vectorstore.as_retriever(),
                chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
            )
            
            result = qa_chain.invoke({"query": question})
            return result["result"]
        except Exception as e:
            print(f"DEBUG: Error in query: {str(e)}")
            raise e

rag_engine = RAGEngine()

if __name__ == "__main__":
    # --- PPT INGESTION SCRIPT ---
    # Change the path below to your PowerPoint file
    PPT_PATH = r"C:\path\to\your\presentation.pptx"
    
    if os.path.exists(PPT_PATH):
        rag_engine.ingest_powerpoint(PPT_PATH)
    else:
        print(f"Notice: Script-based ingestion skipped. File not found: {PPT_PATH}")
        print("Set a valid PPT_PATH in rag_engine.py and run: python rag_engine.py")
