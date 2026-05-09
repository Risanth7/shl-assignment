import json
import chromadb
from chromadb.utils import embedding_functions

def main():
    print("Loading catalog...")
    with open('catalog.json', 'r', encoding='utf-8') as f:
        catalog = json.load(f)

    print("Initializing ChromaDB...")
    client = chromadb.PersistentClient(path="./chroma_db")
    
    # We will use the default MiniLM-L6-v2 sentence transformer model
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    
    collection_name = "shl_assessments"
    
    # Delete if exists to recreate
    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass

    collection = client.create_collection(
        name=collection_name, 
        embedding_function=sentence_transformer_ef
    )

    documents = []
    metadatas = []
    ids = []

    print(f"Preparing {len(catalog)} products for embedding...")
    for i, product in enumerate(catalog):
        doc = f"{product['name']}. Type: {product['test_type']}. Keys: {product['keys']}. Duration: {product['duration']}. Description: {product['description']}"
        documents.append(doc)
        
        meta = {
            "name": product['name'],
            "test_type": product['test_type'],
            "keys": product['keys'],
            "duration": product['duration'],
            "languages": product['languages'],
            "url": product['url']
        }
        metadatas.append(meta)
        ids.append(str(i))

    print("Adding documents to vector database...")
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    print(f"Successfully processed {len(catalog)} products into ChromaDB.")

if __name__ == "__main__":
    main()
