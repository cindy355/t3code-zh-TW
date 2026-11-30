param([switch]$Restore)
$ErrorActionPreference='Stop'
$base=Join-Path $env:LOCALAPPDATA 'Programs\t3code'
$exe=Join-Path $base 'T3 Code (Beta).exe'
$live=Join-Path $base 'resources\server.asar'
$sourceHash='1A6F9C5A4E467F0870A15C3991D3CA587C900BEFD646F75A9F1BCFAB308C0543'
$targetHash='BD3DB88CDA58BB1C46F099C51A06A128074549C52B1ED036345878BEF0E5DFFC'
$package=Join-Path $PSScriptRoot 'server.zh-TW.asar'
$oldLang='zh'
$newLang='zh-TW'
if($Restore){
    $sourceHash,$targetHash=$targetHash,$sourceHash
    $package=Join-Path $PSScriptRoot 'server.original.asar'
    $oldLang,$newLang=$newLang,$oldLang
}
$log=Join-Path $PSScriptRoot 'install-status.txt'
$staged=$live+'.'+[Guid]::NewGuid().ToString('N')+'.tmp'
function ActiveApp { Get-Process -Name 'T3 Code (Beta)' -ErrorAction SilentlyContinue | Where-Object Path -eq $exe }
try {
    if(!$Restore -and (Get-FileHash -LiteralPath (Join-Path $PSScriptRoot 'server.original.asar')).Hash -ne $sourceHash){throw 'Original backup missing or invalid. Run build.py first.'}
    $current=(Get-FileHash -LiteralPath $live).Hash
    if($current -notin $sourceHash,$targetHash){throw 'The installed T3 Code version has changed.'}
    if($current -ne $targetHash) {
        [IO.File]::Copy($package,$staged)
        if((Get-FileHash -LiteralPath $staged).Hash -ne $targetHash){throw 'Package checksum mismatch.'}
    }
    Write-Host 'Close T3 Code to finish. You can reopen it once this command returns.'
    'Ready. Waiting for T3 Code to exit.' | Set-Content -LiteralPath $log
    while(ActiveApp){Start-Sleep -Milliseconds 300}
    if([IO.File]::Exists($staged)){
        if((Get-FileHash -LiteralPath $live).Hash -ne $sourceHash){throw 'Installation changed while waiting.'}
        while(ActiveApp){Start-Sleep -Milliseconds 300}
        [IO.File]::Replace($staged,$live,[System.Management.Automation.Language.NullString]::Value)
    }
    $settings=Join-Path $env:USERPROFILE '.t3\userdata\client-settings.json'
    if([IO.File]::Exists($settings)){
        $original=[IO.File]::ReadAllText($settings)
        $parsed=$original | ConvertFrom-Json
        if($parsed.language -ceq $oldLang){
            $pattern='("language"\s*:\s*")'+[regex]::Escape($oldLang)+'(")'
            if([regex]::Matches($original,$pattern).Count -eq 1){
                $updated=[regex]::Replace($original,$pattern,('${1}'+$newLang+'${2}'))
                if(($updated | ConvertFrom-Json).language -cne $newLang){throw 'Language preference validation failed.'}
                $temp=$settings+'.'+[Guid]::NewGuid().ToString('N')+'.tmp'
                [IO.File]::WriteAllText($temp,$updated,[Text.UTF8Encoding]::new($false))
                if([IO.File]::ReadAllText($settings) -ceq $original){[IO.File]::Replace($temp,$settings,($settings+'.before-t3-language'))}
                if([IO.File]::Exists($temp)){[IO.File]::Delete($temp)}
            }
        }
    }
    "Installed. Language: $newLang" | Set-Content -LiteralPath $log
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    $_.Exception.Message | Set-Content -LiteralPath $log
    exit 1
} finally { if([IO.File]::Exists($staged)){[IO.File]::Delete($staged)} }
