# Cosmos DB RBAC Setup

Set up Azure Cosmos DB with RBAC authentication.

**Note:** Data plane SDK cannot create databases/containers. Use control plane (Management SDK).

## Files (in execution order)

1. `1-create-service-principal.ps1` - Create Service Principal
2. `2-create-cosmosdb-account.ps1` - Create Cosmos DB account
3. `3-assign-control-plane-role.ps1` - Assign control plane role
4. `4-assign-data-plane-role.ps1` - Assign data plane RBAC role
5. `5-test-control-plane.py` - Create DB/container via Management SDK
6. `6-test-data-plane.py` - Test CRUD operations on documents

## Quick Start

```powershell
# 0. Login
az login

# 1. Create Service Principal
.\1-create-service-principal.ps1

# 2. Edit .env file (add RESOURCE_GROUP, ACCOUNT_NAME, AZURE_SUBSCRIPTION_ID)

# 3. Create Cosmos DB account
.\2-create-cosmosdb-account.ps1

# 4. Assign control plane role
.\3-assign-control-plane-role.ps1

# 5. Assign data plane role
.\4-assign-data-plane-role.ps1

# 6. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 7. Install dependencies
pip install -r requirements.txt

# 8. Test control plane (creates DB/container)
python 5-test-control-plane.py

# 9. Test data plane (CRUD operations on documents)
python 6-test-data-plane.py
```

## Troubleshooting

**403 Forbidden**
- Wait 5-10 minutes for role propagation
- Verify OBJECT_ID in .env

**Missing Environment Variables**
- Check all values in .env file are set
