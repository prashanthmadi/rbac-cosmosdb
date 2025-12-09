import os
import sys
from datetime import datetime
from azure.identity import ClientSecretCredential
from azure.mgmt.cosmosdb import CosmosDBManagementClient
from azure.mgmt.cosmosdb.models import (
    SqlDatabaseCreateUpdateParameters,
    SqlDatabaseResource,
    SqlContainerCreateUpdateParameters,
    SqlContainerResource,
    ContainerPartitionKey,
    CreateUpdateOptions
)
from azure.cosmos import CosmosClient, exceptions
from dotenv import load_dotenv

load_dotenv()

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
AZURE_CLIENT_ID = os.getenv("AZURE_CLIENT_ID")
AZURE_CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET")
AZURE_TENANT_ID = os.getenv("AZURE_TENANT_ID")
SUBSCRIPTION_ID = os.getenv("AZURE_SUBSCRIPTION_ID")
RESOURCE_GROUP = os.getenv("RESOURCE_GROUP")
ACCOUNT_NAME = os.getenv("ACCOUNT_NAME")
DATABASE_NAME = os.getenv("DATABASE_NAME", "testdb")
CONTAINER_NAME = os.getenv("CONTAINER_NAME", "testcol")
PARTITION_KEY_PATH = "/category"


def create_database_and_container():
    try:
        credential = ClientSecretCredential(
            tenant_id=AZURE_TENANT_ID,
            client_id=AZURE_CLIENT_ID,
            client_secret=AZURE_CLIENT_SECRET
        )
        
        mgmt_client = CosmosDBManagementClient(credential, SUBSCRIPTION_ID)
        
        print("Creating database...")
        db_params = SqlDatabaseCreateUpdateParameters(
            resource=SqlDatabaseResource(id=DATABASE_NAME),
            options=CreateUpdateOptions(throughput=400)
        )
        mgmt_client.sql_resources.begin_create_update_sql_database(
            RESOURCE_GROUP, ACCOUNT_NAME, DATABASE_NAME, db_params
        ).result()
        print(f"[OK] Database: {DATABASE_NAME}")
        
        print("Creating container...")
        container_params = SqlContainerCreateUpdateParameters(
            resource=SqlContainerResource(
                id=CONTAINER_NAME,
                partition_key=ContainerPartitionKey(paths=[PARTITION_KEY_PATH], kind="Hash")
            ),
            options=CreateUpdateOptions(throughput=400)
        )
        mgmt_client.sql_resources.begin_create_update_sql_container(
            RESOURCE_GROUP, ACCOUNT_NAME, DATABASE_NAME, CONTAINER_NAME, container_params
        ).result()
        print(f"[OK] Container: {CONTAINER_NAME}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_data_operations():
    try:
        credential = ClientSecretCredential(
            tenant_id=AZURE_TENANT_ID,
            client_id=AZURE_CLIENT_ID,
            client_secret=AZURE_CLIENT_SECRET
        )
        
        client = CosmosClient(COSMOS_ENDPOINT, credential=credential)
        container = client.get_database_client(DATABASE_NAME).get_container_client(CONTAINER_NAME)
        
        item = {"id": "test-1", "category": "testing", "timestamp": datetime.now().isoformat()}
        
        try:
            container.create_item(body=item)
            print("[OK] CREATE")
        except exceptions.CosmosResourceExistsError:
            pass
        
        item = container.read_item(item="test-1", partition_key="testing")
        print("[OK] READ")
        
        item['updated'] = True
        container.upsert_item(body=item)
        print("[OK] UPDATE")
        
        items = list(container.query_items(
            query="SELECT * FROM c WHERE c.category = @cat",
            parameters=[{"name": "@cat", "value": "testing"}]
        ))
        print(f"[OK] QUERY ({len(items)} items)")
        
        container.delete_item(item="test-1", partition_key="testing")
        print("[OK] DELETE")
        
        return True
    except Exception as e:
        print(f"[FAILED] Error: {e}")
        return False


if __name__ == "__main__":
    required = [COSMOS_ENDPOINT, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET, AZURE_TENANT_ID, 
                SUBSCRIPTION_ID, RESOURCE_GROUP, ACCOUNT_NAME, DATABASE_NAME, CONTAINER_NAME]
    
    if not all(required):
        print("ERROR: Missing environment variables. Check .env file.")
        sys.exit(1)
    
    print("\n=== Management SDK Test ===")
    if not create_database_and_container():
        print("\nRun: .\\3-assign-control-plane-role.ps1")
        sys.exit(1)
    
    print("\n=== Data Plane Test ===")
    if test_data_operations():
        print("\n[OK] All tests passed")
        sys.exit(0)
    else:
        sys.exit(1)
