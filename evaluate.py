import glob
import re
import numpy as np
from agent import AssessmentAgent

def extract_queries_and_targets():
    data = []
    md_files = glob.glob('sample_conversations/GenAI_SampleConversations/*.md')
    
    for file_path in md_files:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Very simple extraction for evaluation:
        # User queries are blockquotes
        # Target products are in the tables
        user_turns = re.findall(r'>\s*(.*?)(?=\n)', content)
        target_products = re.findall(r'\|\s*\d+\s*\|\s*([^|]+?)\s*\|', content)
        
        if user_turns and target_products:
            # We'll use the combined user query history as the query
            query = " ".join(user_turns)
            targets = [p.strip() for p in set(target_products)]
            data.append({"query": query, "targets": targets})
            
    return data

def calculate_metrics(agent, data):
    recalls = []
    aps = []
    
    for item in data:
        query = item['query']
        targets = item['targets']
        
        # Retrieve top 3
        retrieved = agent.retrieve_assessments(query, top_k=3)
        retrieved_names = [acc['name'] for acc in retrieved]
        
        # Calculate Recall@3
        hits = 0
        for target in targets:
            # Exact or partial match
            if any(target.lower() in r.lower() or r.lower() in target.lower() for r in retrieved_names):
                hits += 1
        recall = hits / len(targets) if targets else 0
        recalls.append(recall)
        
        # Calculate Average Precision@3
        ap = 0
        hits_so_far = 0
        for i, r_name in enumerate(retrieved_names):
            if any(target.lower() in r_name.lower() or r_name.lower() in target.lower() for target in targets):
                hits_so_far += 1
                ap += hits_so_far / (i + 1)
        ap = ap / min(len(targets), 3) if targets else 0
        aps.append(ap)
        
    mean_recall = np.mean(recalls)
    map_score = np.mean(aps)
    
    print(f"Evaluated {len(data)} conversations.")
    print(f"Mean Recall@3: {mean_recall:.4f}")
    print(f"MAP@3: {map_score:.4f}")

if __name__ == "__main__":
    print("Initializing Agent for Evaluation... (Requires API Key to run generation, but not for retrieval if using Chroma directly)")
    agent = AssessmentAgent()
    data = extract_queries_and_targets()
    calculate_metrics(agent, data)
