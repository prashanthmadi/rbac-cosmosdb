Get-Content ".env" | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]*?)\s*=\s*(.*?)\s*$') {
        Set-Item -Path "env:$($matches[1])" -Value $matches[2]
    }
}

$objectId = $env:OBJECT_ID
$resourceGroup = $env:RESOURCE_GROUP
$subscriptionId = $env:AZURE_SUBSCRIPTION_ID

if (-not $objectId -or -not $resourceGroup -or -not $subscriptionId) {
    Write-Host "ERROR: Missing OBJECT_ID, RESOURCE_GROUP, or AZURE_SUBSCRIPTION_ID in .env"
    exit 1
}

Write-Host "Assigning DocumentDB Account Contributor role..."

az role assignment create `
    --assignee $objectId `
    --role "DocumentDB Account Contributor" `
    --scope "/subscriptions/$subscriptionId/resourceGroups/$resourceGroup"

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Control plane role assigned"
    Write-Host "`nNext: .\4-assign-data-plane-role.ps1"
} else {
    Write-Host "[FAILED] Ensure you have Owner/User Access Administrator permissions"
}
