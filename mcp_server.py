import os
import json
from mcp.server.fastmcp import FastMCP
from supabase import create_client, Client
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY environment variables.")

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Initialize the embedding model (only loaded once when the server starts)
# This uses the exact same model we use for ingestion to ensure the vectors match
model = SentenceTransformer('all-MiniLM-L6-v2')

# Create the MCP Server
mcp = FastMCP("Second Brain KMS")

@mcp.tool()
def search_second_brain(query: str, limit: int = 5) -> str:
    """
    Search the Second Brain Knowledge Management System for highly-dense insights 
    matching the user's query. This system contains all of Matt's parsed transcripts, 
    notes, and learnings.
    
    Args:
        query: The topic, question, or keyword to search for.
        limit: The maximum number of insights to return (default 5).
    """
    try:
        # Vectorize the search query
        query_vector = model.encode(query).tolist()
        
        # Call the Supabase RPC function for pgvector similarity search
        response = supabase.rpc(
            "match_insights",
            {
                "query_embedding": query_vector,
                "match_threshold": 0.3, # Adjust based on empirical testing
                "match_count": limit
            }
        ).execute()
        
        results = response.data
        
        if not results:
            return f"No relevant insights found in the Second Brain for '{query}'."
            
        # Format the results into a clean string for the LLM client to parse
        formatted_output = f"Second Brain Search Results for: '{query}'\n\n"
        
        for i, match in enumerate(results, 1):
            formatted_output += f"--- Result {i} (Similarity: {match['similarity']:.2f}, Density: {match['density_score']}/10) ---\n"
            formatted_output += f"Source File: {match['source_filename']}\n"
            formatted_output += f"Insight: {match['content']}\n\n"
            
        return formatted_output
        
    except Exception as e:
        return f"Error executing Second Brain search: {str(e)}"

if __name__ == "__main__":
    # Start the FastMCP server via stdio
    mcp.run()
