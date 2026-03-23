import pinecone
import os



pc = pinecone.Pinecone(api_key=os.environ.get("music_pinecone_key"))

index_name = "llama-text-embed-v2-index"

index = pc.Index(index_name)

# Because your index is integrated with a hosted embedding model, you provide inputs as text 
# and Pinecone converts them to dense vectors automatically.
data = [
    {"id": "vec1", "text": "Apple is a popular fruit known for its sweetness and crisp texture."},
    {"id": "vec2", "text": "The tech company Apple is known for its innovative products like the iPhone."},
    {"id": "vec3", "text": "Many people enjoy eating apples as a healthy snack."},
    {"id": "vec4", "text": "Apple Inc. has revolutionized the tech industry with its sleek designs and user-friendly interfaces."},
    {"id": "vec5", "text": "An apple a day keeps the doctor away, as the saying goes."},
    {"id": "vec6", "text": "Apple Computer Company was founded on April 1, 1976, by Steve Jobs, Steve Wozniak, and Ronald Wayne as a partnership."}
]

'''
index.upsert_records(
    namespace="example-namespace",
    records=data
)
'''

'''
index.delete(
    delete_all=True, 
    namespace="example-namespace"
    )
print("Namespace 'example-namespace' has been cleared.")
'''

# Because your index is integrated with a hosted embedding model, you provide the query as text 
# and Pinecone converts the query to a dense vector automatically.
query = "Tell me about the tech company known as Apple."

results = index.search(
    namespace="example-namespace",
    query={
        "inputs": {"text": query},
        "top_k": 3
    }
)

print(results)