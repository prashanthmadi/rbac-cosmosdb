import os
import sys
from datetime import datetime
from azure.cosmos import CosmosClient, exceptions
from azure.identity import ClientSecretCredential
from dotenv import load_dotenv

load_dotenv()

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
AZURE_CLIENT_ID = os.getenv("AZURE_CLIENT_ID")
AZURE_CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET")
AZURE_TENANT_ID = os.getenv("AZURE_TENANT_ID")
DATABASE_NAME = os.getenv("DATABASE_NAME", "testdb")
CONTAINER_NAME = os.getenv("CONTAINER_NAME", "testcol")


def test_cosmos_rbac():
    try:
        credential = ClientSecretCredential(
            tenant_id=AZURE_TENANT_ID,
            client_id=AZURE_CLIENT_ID,
            client_secret=AZURE_CLIENT_SECRET
        )
        
        client = CosmosClient(COSMOS_ENDPOINT, credential=credential)
        database = client.get_database_client(DATABASE_NAME)
        container = database.get_container_client(CONTAINER_NAME)
        print("[OK] Connected to Cosmos DB")
        
        test_item = {
            "id": "test-item-1",
            "category": "testing",
            "name": "RBAC Test Item",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            container.create_item(body=test_item)
            print("[OK] CREATE")
        except exceptions.CosmosResourceExistsError:
            pass
        
        item = container.read_item(item="test-item-1", partition_key="testing")
        print("[OK] READ")
        
        item['updated'] = True
        container.upsert_item(body=item)
        print("[OK] UPDATE")
        
        query = "SELECT * FROM c WHERE c.category = @category"
        items = list(container.query_items(
            query=query,
            parameters=[{"name": "@category", "value": "testing"}],
            enable_cross_partition_query=False
        ))
        print(f"[OK] QUERY ({len(items)} items)")
        
        container.delete_item(item="test-item-1", partition_key="testing")
        print("[OK] DELETE")
        
        print("\n[OK] All operations successful")
        return True
    except Exception as e:
        print(f"\n[FAILED] Error: {e}")
        return False


if __name__ == "__main__":
    if not all([COSMOS_ENDPOINT, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET, AZURE_TENANT_ID]):
        print("ERROR: Missing environment variables. Check .env file.")
        sys.exit(1)
    
    sys.exit(0 if test_cosmos_rbac() else 1)
