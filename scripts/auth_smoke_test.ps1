Param(
    [string]$BaseUrl = "http://localhost:8000/api/v1",
    [string]$Password = "TestAuth123!"
)

$ErrorActionPreference = 'Stop'

function Write-Section($text) {
    Write-Host "`n=== $text ===" -ForegroundColor Cyan
}

try {
    Write-Section "Preparing test data"
    $ts = Get-Date -Format 'yyyyMMddHHmmss'
    $Email = "auth_test_${ts}@example.com"
    $FullName = 'Auth Test User'
    $Org = 'Test Org'

    Write-Host ("Registering user: {0}" -f $Email)

    $regBody = @{ email=$Email; full_name=$FullName; password=$Password; organization_name=$Org } | ConvertTo-Json
    $regResp = Invoke-RestMethod -Method Post -Uri ("$BaseUrl/auth/register") -ContentType 'application/json' -Body $regBody

    if (-not $regResp.data) { throw "Unexpected register response format: $($regResp | ConvertTo-Json -Depth 6)" }
    Write-Host "Register OK" -ForegroundColor Green

    $loginBody = @{ email=$Email; password=$Password } | ConvertTo-Json
    $loginResp = Invoke-RestMethod -Method Post -Uri ("$BaseUrl/auth/login") -ContentType 'application/json' -Body $loginBody

    $token = $loginResp.data.token.access_token
    if (-not $token) { throw "No access_token in login response: $($loginResp | ConvertTo-Json -Depth 6)" }
    Write-Host "Login OK; token acquired" -ForegroundColor Green

    $meResp = Invoke-RestMethod -Method Get -Uri ("$BaseUrl/users/me") -Headers @{ Authorization = "Bearer $token" }
    if (-not $meResp.data) { throw "Unexpected /users/me response: $($meResp | ConvertTo-Json -Depth 6)" }
    Write-Host "GET /users/me OK" -ForegroundColor Green

    $summary = [PSCustomObject]@{
        Email = $Email
        UserId = $meResp.data.id
        Name = $meResp.data.full_name
        TokenPrefix = $token.Substring(0,16)
    }

    Write-Section "Summary"
    $summary | Format-List | Out-String | Write-Host

    exit 0
}
catch {
    Write-Host "Error during auth smoke test:" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red

    if ($_.Exception.Response -and ($_.Exception.Response -is [System.Net.WebResponse])) {
        try {
            $respStream = $_.Exception.Response.GetResponseStream()
            $reader = New-Object System.IO.StreamReader($respStream)
            $body = $reader.ReadToEnd()
            Write-Host "Response body:" -ForegroundColor Yellow
            Write-Host $body
        } catch {}
    }
    exit 1
}
