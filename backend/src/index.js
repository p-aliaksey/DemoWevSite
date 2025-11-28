import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { execFile } from 'child_process';
import { promisify } from 'util';

dotenv.config();

const app = express();
app.use(cors());
app.use(express.json());

const PORT = process.env.PORT || 4000;

const execFileAsync = promisify(execFile);

// Helper: run PowerShell to get IIS sites and bindings
async function getIisSites() {
  // The command outputs objects with Name and Bindings (protocol + host:port)
  const psScript = `
  [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
  Import-Module WebAdministration
  $sites = Get-Website | Select-Object Name, State, Bindings
  $result = @()
  foreach ($s in $sites) {
    # Все биндинги сайта → базовые URL
    $baseUrls = @()
    foreach ($b in $s.Bindings.Collection) {
      $proto = $b.protocol
      $bindingInfo = $b.bindingInformation -split ':', 3
      $port = $bindingInfo[1]
      $hostHeader = $bindingInfo[2]
      $scheme = if ($proto -eq 'https') { 'https' } else { 'http' }
      $hostName = if ([string]::IsNullOrWhiteSpace($hostHeader)) { 'localhost' } else { $hostHeader }
      if (($scheme -eq 'http' -and $port -eq '80') -or ($scheme -eq 'https' -and $port -eq '443')) { $portPart = '' } else { $portPart = ':' + $port }
      $baseUrls += "$($scheme)://$($hostName)$($portPart)"
    }

    # Приложения (обычно опубликованные веб-базы 1С)
    $apps = Get-WebApplication -Site $s.Name 2>$null
    foreach ($a in $apps) {
      $appPath = $a.Path.TrimStart('/')
      foreach ($base in $baseUrls) {
        $result += [PSCustomObject]@{
          Name = if ($appPath) { $appPath } else { $s.Name }
          State = $s.State
          Url = if ($appPath) { "$base/$appPath/" } else { "$base/" }
        }
      }
    }

    # Виртуальные каталоги (на случай, если используются вместо приложений)
    $vdirs = Get-WebVirtualDirectory -Site $s.Name 2>$null | Where-Object { $_.Path -ne '/' }
    foreach ($v in $vdirs) {
      $vPath = $v.Path.TrimStart('/')
      foreach ($base in $baseUrls) {
        $result += [PSCustomObject]@{
          Name = $vPath
          State = $s.State
          Url = "$base/$vPath/"
        }
      }
    }
  }
  $result | Sort-Object -Property Name -Unique | ConvertTo-Json -Depth 4 -Compress
  `;

  const { stdout } = await execFileAsync('powershell.exe', ['-NoLogo', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', psScript], { windowsHide: true });

  try {
    const parsed = JSON.parse(stdout);
    // Ensure array
    return Array.isArray(parsed) ? parsed : [parsed];
  } catch (e) {
    // Fallback: return empty array on parse issue
    return [];
  }
}

app.get('/health', (_req, res) => {
  res.json({ status: 'ok' });
});

app.get('/api/sites', async (_req, res) => {
  try {
    const sites = await getIisSites();
    // Keep minimal fields for frontend
    const simplified = sites.map(s => ({ name: s.Name, state: s.State, url: s.Url }));
    res.json({ sites: simplified });
  } catch (err) {
    res.status(500).json({ error: 'Failed to fetch IIS sites', details: String(err) });
  }
});


app.listen(PORT, () => {
  // eslint-disable-next-line no-console
  console.log(`Backend listening on port ${PORT}`);
});


