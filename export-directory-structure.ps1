# LEGACY UTILITY SCRIPT - NOT PRIMARY LOGIC
# This PowerShell script is maintained for reference and legacy compatibility.
# Primary logic has been migrated to wbl_core.reports.write_path_list.
# Use the wbl_core Python library for new implementations.

# Script to export the directory structure of E:\_women to a text file
# The output file will be saved in the same directory as this script

# Get the directory where this script is located
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Define the target directory to scan
$targetDir = "E:\_women"

# Define the output file path (in the same directory as the script)
$outputFile = Join-Path -Path $scriptPath -ChildPath "list.txt"

# Check if the target directory exists
if (-not (Test-Path -Path $targetDir -PathType Container)) {
    Write-Error "The directory '$targetDir' does not exist."
    exit 1
}

try {
    # Get directory structure and export to file
    Get-ChildItem -Path $targetDir -Recurse | 
        Select-Object FullName | 
        ForEach-Object { $_.FullName.Replace($targetDir, "E:\_women") } | 
        Out-File -FilePath $outputFile -Encoding utf8
    
    Write-Output "Directory structure has been exported to: $outputFile"
} 
catch {
    Write-Error "An error occurred: $_"
    exit 1
}