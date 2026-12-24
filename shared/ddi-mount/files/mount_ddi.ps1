param(
    [Parameter(Mandatory = $true)][string]$Udid
)
$env:PYMOBILEDEVICE3_UDID = $Udid
python -m pymobiledevice3 mounter auto-mount
if ($LASTEXITCODE -ne 0) { throw "mounter auto-mount failed with exit code $LASTEXITCODE" }
python -m pymobiledevice3 mounter list
