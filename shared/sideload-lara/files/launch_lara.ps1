param(
    [Parameter(Mandatory = $true)][string]$Udid,
    [Parameter(Mandatory = $true)][string]$BundleId
)
$env:PYMOBILEDEVICE3_UDID = $Udid
python -m pymobiledevice3 developer dvt launch $BundleId
