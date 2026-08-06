$bin = 'C:\Program Files\PostgreSQL\18\bin'
$userPath = [Environment]::GetEnvironmentVariable('Path','User')
if ($userPath -notlike "*$bin*") {
    if ([string]::IsNullOrEmpty($userPath)) {
        [Environment]::SetEnvironmentVariable('Path', $bin, 'User')
    } else {
        [Environment]::SetEnvironmentVariable('Path', "$userPath;$bin", 'User')
    }
}
$env:Path = "$env:Path;$bin"
if (Get-Command pgbench -ErrorAction SilentlyContinue) {
    Write-Output 'pgbench available in current shell'
} else {
    Write-Output 'pgbench not found in current shell yet - reopen shell'
}
