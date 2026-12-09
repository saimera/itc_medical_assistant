from dotenv import load_dotenv

from services.query_rewrite_service import rewrite_search_query

load_dotenv

query = input("enter a query: ").strip()

print(f"orignal query: {query}")
print(f"rewrited query: {rewrite_search_query(query)}")

