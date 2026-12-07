<#
.SYNOPSIS
    Posts every FHIR transaction Bundle in data/fhir/bundles to a FHIR server.

.DESCRIPTION
    A transaction Bundle is sent with a single HTTP POST to the server's base URL.
    The server processes all entries atomically: either every resource is stored,
    or none is. The response is a "transaction-response" Bundle with one status
    line per entry (201 Created on the first load, 200 OK on later loads).

.EXAMPLE
    ./scripts/load-bundles.ps1
    ./scripts/load-bundles.ps1 -BaseUrl https://hapi.fhir.org/baseR4   # public test server - synthetic data only!
#>
param(
    [string]$BaseUrl = "http://localhost:8080/fhir"
)

$ErrorActionPreference = "Stop"
$bundleDir = Join-Path $PSScriptRoot "..\data\fhir\bundles"

Get-ChildItem -Path $bundleDir -Filter *.json | Sort-Object Name | ForEach-Object {
    Write-Host "POST $($_.Name) -> $BaseUrl" -ForegroundColor Cyan
    $body = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8)
    $response = Invoke-RestMethod -Method Post -Uri $BaseUrl `
        -ContentType "application/fhir+json; charset=utf-8" `
        -Body ([System.Text.Encoding]::UTF8.GetBytes($body))

    foreach ($entry in $response.entry) {
        Write-Host ("    {0,-16} {1}" -f $entry.response.status, $entry.response.location)
    }
}
