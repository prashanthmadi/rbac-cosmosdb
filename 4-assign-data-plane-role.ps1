Get-Content ".env" | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]*?)\s*=\s*(.*?)\s*$') {
        Set-Item -Path "env:$($matches[1])" -Value $matches[2]
    }
}

$resourceGroup = $env:RESOURCE_GROUP
$accountName = $env:ACCOUNT_NAME
$principalId = $env:OBJECT_ID

if (-not $principalId -or -not $resourceGroup -or -not $accountName) {
    Write-Host "ERROR: OBJECT_ID, RESOURCE_GROUP, and ACCOUNT_NAME required in .env"
    exit 1
}

Write-Host "Assigning data plane RBAC role..."

$roleJson = @"
{"RoleName":"Data Manager","Type":"CustomRole","AssignableScopes":["/"],"Permissions":[{"DataActions":["Microsoft.DocumentDB/databaseAccounts/readMetadata","Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers/*","Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers/items/*"]}]}
"@

$roleFile = "$env:TEMP\role.json"
$roleJson | Out-File -FilePath $roleFile -Encoding utf8

az cosmosdb sql role definition create --account-name $accountName --resource-group $resourceGroup --body "@$roleFile"

$roleId = az cosmosdb sql role definition list --account-name $accountName --resource-group $resourceGroup --query "[?roleName=='Data Manager'].id" -o tsv

az cosmosdb sql role assignment create --account-name $accountName --resource-group $resourceGroup --role-definition-id $roleId --principal-id $principalId --scope "/"

Remove-Item $roleFile -ErrorAction SilentlyContinue

Write-Host "[OK] Data plane role assigned"
Write-Host "`nNext: .\5-test-control-plane.py"
