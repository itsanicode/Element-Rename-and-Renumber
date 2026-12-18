#Requires -Version 5.1
# Quick Marks for pyRevit / Revit 2026
# Open in Windows PowerShell ISE, review the script, and press F5.
# All files are included. The original ZIP is stored as short Base64 strings below. No internet access is needed.
& {
    $ErrorActionPreference = 'Stop'
    $extensions = Join-Path $env:APPDATA 'pyRevit\Extensions'
    $target = Join-Path $extensions 'QuickMarks.extension'
    $runId = [Guid]::NewGuid().ToString('N').Substring(0, 12)
    $stage = Join-Path $extensions ('.qm-' + $runId)
    $backup = $null
    if (Test-Path -LiteralPath $target) {
        $old = Get-Item -LiteralPath $target -Force
        if (-not $old.PSIsContainer -or ($old.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "The destination is a file or a linked folder. It was left unchanged. $target"
        }
    }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [void][IO.Directory]::CreateDirectory($extensions)
    [void](New-Item -ItemType Directory -Path $stage)
    try {
        Write-Host 'Preparing Quick Marks and checking all seven files...'
        $archiveData = @(
            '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'
            'AAAACADgbpJdLp7yqMAAAAAHAQAAVAAAAFF1aWNrTWFya3MuZXh0ZW5zaW9uL1F1aWNrIE1hcmtzLnRhYi9OdW1iZXJpbmcucGFuZWwvUmVu'
            'dW1iZXIucHVzaGJ1dHRvbi9idW5kbGUueWFtbCWOsU4DMRBEe3/FKDWcUAqKa1EKCgSiRoqMvSRLzmuz3guJxMfjVdqdfW/G2BaasXknWcsn'
            '6Ye8RD31TbBaF+M24y8ATwunE+hn5VZIDCy4vbMcUDWTTnhT6h27nmAVTenM9DsNdpfZYEfy2xdfECWjW1Rz9ma581wQW1uuTj/nUcJ2hW9x'
            'x6t4MBxp7VbL6B8GSQSji6FFjYWMFNyRjlEOlKeQqng6I9d037R+U7JQWPY+zfZn0s5VZmwfto/hH1BLAwQUAAAACACzbpJd9oPYMxgJAAAb'
            'CQAAUQAAAFF1aWNrTWFya3MuZXh0ZW5zaW9uL1F1aWNrIE1hcmtzLnRhYi9OdW1iZXJpbmcucGFuZWwvUmVudW1iZXIucHVzaGJ1dHRvbi9p'
            'Y29uLnBuZ31WazjTDR/+byZjTs1WmXNRchhJ2eN8GiY5pMiFDbNpTaOkDeVZyDFSSZGwTAkTooea86HSHFJOhZbDKmfSTKHX8/V9r+v9cP/u'
            '6/rd96f7y32nuLs6ykihpAAAkME52Z/Y5oB/Ad2xfSfu0THbJBnu5BMBALJt/wL0KqwkePupeBF7+qJnGPkiPfACCaDT6WgKjRpBDAwnocMu'
            'hNxfMEcBALQEZ29zkpE3n3clFPFKsbNgpEFu0qzg9o5Pw0dSMHMBcEMn9X6d9H73D2wNjiRHz7l/x53SC7oPvSiaiPiEMy1ZpbjSo+l+pexT'
            'kJKHcD5Y38OTlXlS3r7s9M0mOcfIIDORYcZi6Nzv4QdbX5QtP48tzM91L6BMm/7QLi1cWRPUP7gRIshwd9YIl33zXUn0tyOUb2gLJO0EY67L'
            'NwcmALL7IOF7NJhtUJCyw39Lk1166ukxFlrL3wlAsBLTbL5J65WiWItaUUE0vT8i5pbXgbfwZrU0FYiGVZXpsrnA1d3cG558ByxqHHhT/ULd'
            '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'
            '+H1KLFPUIA4b9f8l/wdQSwECFAMUAAAACAAFcJJdbI+FSboFAADzDgAAKwAAAAAAAAAAAAAAgIEAAAAAUXVpY2tNYXJrcy5leHRlbnNpb24v'
            'bGliL3F1aWNrbWFya3NfY29yZS5weVBLAQIUAxQAAAAIAAVwkl0TWUrtDgcAAA4UAABSAAAAAAAAAAAAAACAgQMGAABRdWlja01hcmtzLmV4'
            'dGVuc2lvbi9RdWljayBNYXJrcy50YWIvTnVtYmVyaW5nLnBhbmVsL1JlbnVtYmVyLnB1c2hidXR0b24vc2NyaXB0LnB5UEsBAhQDFAAAAAgA'
            'Dm+SXQeL8/0tCAAAbScAAFUAAAAAAAAAAAAAAICBgQ0AAFF1aWNrTWFya3MuZXh0ZW5zaW9uL1F1aWNrIE1hcmtzLnRhYi9OdW1iZXJpbmcu'
            'cGFuZWwvUmVudW1iZXIucHVzaGJ1dHRvbi9QcmV2aWV3LnhhbWxQSwECFAMUAAAACADgbpJdLp7yqMAAAAAHAQAAVAAAAAAAAAAAAAAAgIEh'
            'FgAAUXVpY2tNYXJrcy5leHRlbnNpb24vUXVpY2sgTWFya3MudGFiL051bWJlcmluZy5wYW5lbC9SZW51bWJlci5wdXNoYnV0dG9uL2J1bmRs'
            'ZS55YW1sUEsBAhQDFAAAAAgAs26SXfaD2DMYCQAAGwkAAFEAAAAAAAAAAAAAAICBUxcAAFF1aWNrTWFya3MuZXh0ZW5zaW9uL1F1aWNrIE1h'
            'cmtzLnRhYi9OdW1iZXJpbmcucGFuZWwvUmVudW1iZXIucHVzaGJ1dHRvbi9pY29uLnBuZ1BLAQIUAxQAAAAIALNukl2uo3wtDQkAABAJAABW'
            'AAAAAAAAAAAAAACAgdogAABRdWlja01hcmtzLmV4dGVuc2lvbi9RdWljayBNYXJrcy50YWIvTnVtYmVyaW5nLnBhbmVsL1JlbnVtYmVyLnB1'
            'c2hidXR0b24vaWNvbi5kYXJrLnBuZ1BLAQIUAxQAAAAIAHJvkl262I0dUAsAAEAZAAAPAAAAAAAAAAAAAACAgVsqAABRdWlja1N0YXJ0Lmh0'
            'bWxQSwUGAAAAAAcABwAeAwAA2DUAAAAA'
        ) -join ''
        $zipPath = Join-Path $stage 'QuickMarks.zip'
        [IO.File]::WriteAllBytes($zipPath, [Convert]::FromBase64String($archiveData))
        $archiveHash = '9dc0203de7f87218540a94114682adb49f4df4148ba6ca5f447fb558e452ce13'
        if ((Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash -ne $archiveHash) {
            throw 'File verification failed. Download the complete installer and open it directly in PowerShell ISE.'
        }
        $unpacked = Join-Path $stage 'unpacked'
        [IO.Compression.ZipFile]::ExtractToDirectory($zipPath, $unpacked)
        $ready = Join-Path $unpacked 'QuickMarks.extension'
        [IO.File]::Move((Join-Path $unpacked 'QuickStart.html'), (Join-Path $ready 'QuickStart.html'))
        $expectedFiles = @{
            'lib\quickmarks_core.py' = '3b08f7d70e6384cc316f03f5adc35a3ca5f0d6c478e0d8d3887c29cc958e5971'
            'Quick Marks.tab\Numbering.panel\Renumber.pushbutton\script.py' = 'd513c36213e28c0e3566259c1462a8c60ef60feba69cec3216d22af6ed96571c'
            'Quick Marks.tab\Numbering.panel\Renumber.pushbutton\Preview.xaml' = 'bf1e8e2ed754455d5bbc4cbff72e18e6e9e2532c5ee5d4d0fb29d36d07d16296'
            'Quick Marks.tab\Numbering.panel\Renumber.pushbutton\bundle.yaml' = '57f07e7e160cdd9579acf36b8d410ab02a3cf0d4720a9cce2a5b45cd9335c029'
            'Quick Marks.tab\Numbering.panel\Renumber.pushbutton\icon.png' = 'a81a11c117e4658cdf66a57d62ea33613427e57acfc50ed524afabdc809496c1'
            'Quick Marks.tab\Numbering.panel\Renumber.pushbutton\icon.dark.png' = 'e3371fc673e33241c425f5989a85a496e04107b9fb80b3d39ccaea86b50bb358'
            'QuickStart.html' = 'b8a0149e26d31c5027af3b32c3b908c145797c48c99f315a9ceb4170c1386bc2'
        }
        foreach ($name in $expectedFiles.Keys) {
            $path = Join-Path $ready $name
            if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $expectedFiles[$name]) {
                throw "File verification failed for $name. Your previous installation is unchanged."
            }
        }

        # Keep previous installations outside the active Extensions directory.
        if (Test-Path -LiteralPath $target -PathType Container) {
            $backupRoot = Join-Path (Split-Path -Parent $extensions) 'QuickMarks-Backups'
            [void][IO.Directory]::CreateDirectory($backupRoot)
            $backupPath = Join-Path $backupRoot ((Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + $runId)
            [IO.Directory]::Move($target, $backupPath)
            $backup = $backupPath
        }
        try {
            [IO.Directory]::Move($ready, $target)
        } catch {
            if ($backup -and -not [IO.Directory]::Exists($target)) {
                Write-Warning "Installation failed. Restoring the previous version from $backup"
                [IO.Directory]::Move($backup, $target)
            }
            throw
        }
    } finally {
        # Only clean up the unique staging directory created by this run.
        if ([IO.Directory]::Exists($stage)) {
            [IO.Directory]::Delete($stage, $true)
        }
    }
    Write-Host "Installed Quick Marks in $target" -ForegroundColor Green
    if ($backup) { Write-Host "Previous installation saved in $backup" }
    Write-Host "Guide: $target\QuickStart.html"
    Write-Host 'In Revit 2026, click pyRevit > Reload, then Quick Marks > Numbering > Renumber Marks.'
    Write-Host "If the tab is missing, add $extensions to the custom extension directories in pyRevit Settings."
}
# End of Quick Marks installer v2
