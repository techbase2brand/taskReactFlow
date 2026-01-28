from fastapi import FastAPI, Body
from collections import defaultdict, deque
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
origins = [
   "*"
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,         
    allow_credentials=True,         
    allow_methods=["*"],            
    allow_headers=["*"],            
)


def check_is_dag(nodes, edges):
    try:
        adj = defaultdict(list)
        # Create a set of valid node IDs sent from the frontend
        node_ids = {n.get('id') for n in nodes if n.get('id')}
        in_degree = {n_id: 0 for n_id in node_ids}
        
        for edge in edges:
            u, v = edge.get('source'), edge.get('target')
            # Only count edges if both nodes exist in the current pipeline
            if u in in_degree and v in in_degree:
                adj[u].append(v)
                in_degree[v] += 1
        
        # Kahn's Algorithm
        queue = deque([n for n in in_degree if in_degree[n] == 0])
        visited_count = 0
        
        while queue:
            u = queue.popleft()
            visited_count += 1
            for v in adj[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)
        
        # If visited_count != total nodes, there is a cycle (Not a DAG)
        return visited_count == len(node_ids) if node_ids else True
    except Exception as e:
        print(f"Error calculating DAG: {e}")
        return False   
    
    
@app.post('/pipelines/parse')
async def parse_pipeline(data: dict = Body(...)):
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    
    is_dag = check_is_dag(nodes, edges)
    
    return {
        "num_nodes": len(nodes),
        "num_edges": len(edges),
        "is_dag": is_dag
    }

