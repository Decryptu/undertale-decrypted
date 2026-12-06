# Clones the upstream sources we port from into local/reference/ (ignored).
#   ut-beta    jonloveslegos/Archipelago, branch undertale-beta (Undertale Beta world and client)
#   ap-0.6.8   ArchipelagoMW/Archipelago 0.6.8 (the last core release with worlds/undertale)
# Existing checkouts are fetched, not recloned.
$ErrorActionPreference = "Stop"
$repo = (git rev-parse --show-toplevel).Trim()
$ref = Join-Path $repo "local\reference"
New-Item -ItemType Directory -Force $ref | Out-Null

function Get-Sparse([string]$name, [string]$url, [string]$branch, [string[]]$paths) {
    $dir = Join-Path $ref $name
    if (-not (Test-Path (Join-Path $dir ".git"))) {
        git clone -q --filter=blob:none --sparse --branch $branch $url $dir
        if ($LASTEXITCODE) { throw "clone $url failed" }
        git -C $dir sparse-checkout set @paths
    } else {
        git -C $dir fetch -q --tags origin
        git -C $dir checkout -q $branch
        git -C $dir pull -q --ff-only 2>$null
    }
    Write-Host "$name at $(git -C $dir log -1 --format='%h %cs %s')"
}

Get-Sparse "ut-beta" "https://github.com/jonloveslegos/Archipelago.git" "undertale-beta" @("worlds/undertale_beta")
Get-Sparse "ap-0.6.8" "https://github.com/ArchipelagoMW/Archipelago.git" "0.6.8" @("worlds/undertale")
