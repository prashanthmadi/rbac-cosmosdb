$appName = "cosmos-rbac-test-sp-$(Get-Random -Maximum 9999)"

Write-Host "Creating Service Principal: $appName"

$sp = az ad sp create-for-rbac --name $appName --skip-assignment -o json | ConvertFrom-Json
$objectId = az ad sp show --id $sp.appId --query id -o tsv

Write-Host "[OK] Created"

@"
AZURE_CLIENT_ID=$($sp.appId)
AZURE_CLIENT_SECRET=$($sp.password)
AZURE_TENANT_ID=$($sp.tenant)
OBJECT_ID=$objectId

COSMOS_ENDPOINT=
RESOURCE_GROUP=
ACCOUNT_NAME=
LOCATION=westus2
AZURE_SUBSCRIPTION_ID=

DATABASE_NAME=testdb
CONTAINER_NAME=testcol
"@ | Out-File -FilePath ".env" -Encoding utf8

Write-Host "[OK] Saved to .env"
Write-Host "`nNext: Edit .env and add RESOURCE_GROUP, ACCOUNT_NAME, AZURE_SUBSCRIPTION_ID"
