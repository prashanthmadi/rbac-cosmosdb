Get-Content ".env" | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]*?)\s*=\s*(.*?)\s*$') {
        Set-Item -Path "env:$($matches[1])" -Value $matches[2]
    }
}

$resourceGroup = $env:RESOURCE_GROUP
$accountName = $env:ACCOUNT_NAME
$location = if ($env:LOCATION) { $env:LOCATION } else { "westus2" }

if (-not $resourceGroup -or -not $accountName) {
    Write-Host "ERROR: RESOURCE_GROUP and ACCOUNT_NAME required in .env"
    exit 1
}

Write-Host "Creating Cosmos DB account..."

az group create --name $resourceGroup --location $location

az cosmosdb create `
    --name $accountName `
    --resource-group $resourceGroup `
    --locations regionName=$location failoverPriority=0 isZoneRedundant=False `
    --disable-key-based-metadata-write-access true

$endpoint = "https://$accountName.documents.azure.com:443/"
$envContent = Get-Content ".env" -Raw
if ($envContent -match 'COSMOS_ENDPOINT=.*') {
    $envContent = $envContent -replace 'COSMOS_ENDPOINT=.*', "COSMOS_ENDPOINT=$endpoint"
} else {
    $envContent += "`nCOSMOS_ENDPOINT=$endpoint"
}
$envContent | Set-Content ".env" -NoNewline

Write-Host "[OK] Cosmos DB account created"
Write-Host "`nNext: .\3-assign-control-plane-role.ps1"
