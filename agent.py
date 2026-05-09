import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
import os

class AssessmentAgent:
    def __init__(self, api_key=None, model_name='gemini-1.5-flash'):
        if api_key:
            genai.configure(api_key=api_key)
            
        self.model = genai.GenerativeModel(model_name)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self.collection = self.client.get_collection(
            name="shl_assessments",
            embedding_function=self.sentence_transformer_ef
        )
        self.chat = self.model.start_chat(history=[])
        
    def retrieve_assessments(self, query, top_k=3):
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        assessments = []
        if results['metadatas'] and len(results['metadatas']) > 0:
            for meta in results['metadatas'][0]:
                assessments.append(meta)
        return assessments

    def generate_response(self, user_input, history=""):
        # Retrieve relevant assessments
        retrieved_assessments = self.retrieve_assessments(user_input, top_k=3)
        
        # Format the context
        context = "Relevant SHL Assessments found in the catalog:\n\n"
        for i, acc in enumerate(retrieved_assessments):
            context += f"{i+1}. Name: {acc['name']}\n"
            context += f"   Type: {acc['test_type']}\n"
            context += f"   Keys: {acc['keys']}\n"
            context += f"   Duration: {acc['duration']}\n"
            context += f"   Languages: {acc.get('languages', 'N/A')}\n"
            context += f"   URL: {acc.get('url', 'N/A')}\n\n"
            
        system_prompt = f"""
You are an expert SHL Assessment Recommendation Agent. Your goal is to recommend the best assessments from the SHL catalog based on the user's request.
Always maintain a professional, helpful tone. 

Here is the context of relevant assessments retrieved from the database based on the user's query:
{context}

Respond to the user. If you are recommending products, output a markdown table with the columns exactly as follows:
| # | Name | Test Type | Keys | Duration | Languages | URL |

If you need more information to make a recommendation, ask clarifying questions (e.g., about the role level, industry, or specific skills).
If the user indicates they are happy or the conversation is over, acknowledge it and conclude.
"""

        full_prompt = f"{system_prompt}\n\nUser: {user_input}"
        
        response = self.chat.send_message(full_prompt)
        
        return response.text, retrieved_assessments
