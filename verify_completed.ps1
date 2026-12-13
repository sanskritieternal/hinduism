Add-Type -AssemblyName System.Drawing
$inventoryAuditData = Get-Content -Raw -Encoding UTF8 -LiteralPath 'deity_inventory.json' | ConvertFrom-Json
$masterAuditText = (Get-Content -Raw -Encoding UTF8 -LiteralPath 'Divine_Fantasy_Anime_Master_Prompt_V7.1.txt').Replace("`r`n", "`n")
$permanentMarker = '## 2. PERMANENT ART STYLE'
$masterPermanentTail = $masterAuditText.Substring($masterAuditText.IndexOf($permanentMarker))
$auditRows = @()
foreach ($verifiedEntry in @($inventoryAuditData.entries | Where-Object { $_.status -eq 'verified' })) {
  $finalPath = (Resolve-Path -LiteralPath $verifiedEntry.final_image).Path
  $imageCheck = [System.Drawing.Image]::FromFile($finalPath)
  $widthCheck = $imageCheck.Width
  $heightCheck = $imageCheck.Height
  $formatCheck = $imageCheck.RawFormat.Guid.ToString()
  $imageCheck.Dispose()
  if ($widthCheck -ne $heightCheck -or $formatCheck -ne 'b96b3caf-0728-11d3-9d7b-0000f81ef32e') { throw "Invalid dimensions or format: $finalPath" }
  $imageChecksum = (Get-FileHash -Algorithm SHA256 -LiteralPath $finalPath).Hash.ToLowerInvariant()
  $selectedAttempt = @($verifiedEntry.attempts | Where-Object { $_.path -eq $verifiedEntry.final_image })
  if ($selectedAttempt.Count -gt 0 -and $selectedAttempt[0].sha256 -ne $imageChecksum) { throw "Checksum mismatch: $finalPath" }
  $fullArchivePath = Join-Path $verifiedEntry.folder ('prompts/' + $verifiedEntry.id + '.full-master.txt')
  $fullArchiveText = (Get-Content -Raw -Encoding UTF8 -LiteralPath $fullArchivePath).Replace("`r`n", "`n")
  if ($fullArchiveText.Substring($fullArchiveText.IndexOf($permanentMarker)) -cne $masterPermanentTail) { throw "Permanent master content changed: $fullArchivePath" }
  $submissionPath = Join-Path $verifiedEntry.folder ('prompts/' + $verifiedEntry.id + '.txt')
  $submissionText = Get-Content -Raw -Encoding UTF8 -LiteralPath $submissionPath
  if ($submissionText.Length -gt 32000 -or ([regex]::Matches($submissionText,'(?m)^## \d+\. ').Count -ne 19)) { throw "Submission structure invalid: $submissionPath" }
  $reviewPath = (Resolve-Path -LiteralPath $verifiedEntry.report).Path
  $reviewText = Get-Content -Raw -Encoding UTF8 -LiteralPath $reviewPath
  $checkedLinkCount = 0
  foreach ($reviewLink in [regex]::Matches($reviewText,'\]\(([^)]+)\)')) {
    $linkTarget = $reviewLink.Groups[1].Value
    if ($linkTarget -match '^https?://|^#') { continue }
    if (-not (Test-Path -LiteralPath (Join-Path ([System.IO.Path]::GetDirectoryName($reviewPath)) $linkTarget))) { throw "Broken review link: $reviewPath -> $linkTarget" }
    $checkedLinkCount++
  }
  $auditRows += [pscustomobject]@{id=$verifiedEntry.id; final_image=$verifiedEntry.final_image; width=$widthCheck; height=$heightCheck; png=$true; sha256=$imageChecksum; permanent_sections_content_unchanged=$true; comparison_normalizes_line_endings=$true; submission_sections=19; review_links_checked=$checkedLinkCount; passed=$true}
}
$auditDocument = [pscustomobject]@{date='19 October 2026 (Asia/Calcutta)'; scope='Completed entries only; interim filesystem audit, not collection completion. Permanent-section text compared after CRLF/LF normalization; archive files are not rewritten.'; verified_entries_checked=$auditRows.Count; entries=$auditRows}
[System.IO.File]::WriteAllText((Join-Path (Get-Location) 'VERIFICATION_AUDIT.json'), ($auditDocument | ConvertTo-Json -Depth 8), [System.Text.UTF8Encoding]::new($false))
"Interim audit passed for $($auditRows.Count) verified entries."
$inventoryAuditData.entries | Group-Object status | Select-Object Name,Count
