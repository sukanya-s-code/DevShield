param([string]$Image,[string]$Version,[string]$Broken='0')
$ErrorActionPreference='Stop'
function D { & docker @args; if($LASTEXITCODE -ne 0){throw "Docker command failed: $args"} }
$old = docker ps -a --filter 'name=^/devshield-app$' --format '{{.Names}}'
if($old){ D stop devshield-app; D rename devshield-app devshield-previous }
try {
 D run -d --name devshield-app --restart unless-stopped -p 8090:8000 -e "APP_VERSION=$Version" -e "BROKEN=$Broken" $Image
 $ok=$false
 for($i=0;$i -lt 15;$i++){try{if((Invoke-WebRequest -UseBasicParsing http://localhost:8090/health -TimeoutSec 2).StatusCode -eq 200){$ok=$true;break}}catch{}; Start-Sleep 2}
 if(!$ok){throw 'Health check failed'}
} catch {
 docker rm -f devshield-app
 if($old){D rename devshield-previous devshield-app; D start devshield-app}
 throw
}
if($old){D rm devshield-previous}
