# Module tabs of one Service Studio window through UI Automation (no pointer, no focus). ss_tabs.ps1 <window handle> [index to select] [-Close <module name> or <index>:<module name>]
param([long]$Window, [string]$Index = "", [string]$Close = "")
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$root = [Windows.Automation.AutomationElement]::FromHandle([IntPtr]$Window); $top = $root.Current.BoundingRectangle.Y
function Find-Part($t, $type) { $t.FindFirst([Windows.Automation.TreeScope]::Descendants, (New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::ControlTypeProperty, $type))) }
$tabs = New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::TabItem)
$i = 0; $hits = @(); $only = -1; if ($Close -match '^(\d+):(.+)$') { $only = [int]$Matches[1]; $Close = $Matches[2] }
foreach ($t in $root.FindAll([Windows.Automation.TreeScope]::Descendants, $tabs)) {
  if ($t.Current.BoundingRectangle.Y - $top -gt 60) { continue }
  $p = $t.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern); $x = Find-Part $t ([Windows.Automation.ControlType]::Text); $name = if ($x) { $x.Current.Name } else { "" }
  if ($Close -ne "") { if (($only -lt 0 -or $only -eq $i) -and ((($name -replace '^\* ', '') -split ' \(')[0].Trim() -ceq $Close)) { $hits += $t } } elseif ($Index -eq "") { "{0} {1} {2}" -f $i, $name, $(if ($p.Current.IsSelected) { "(selected)" }) } elseif ("$i" -eq $Index) { $p.Select(); "selected $i $name" }
  $i++
}
if ($Close -ne "") {
  if ($hits.Count -ne 1) { "STOP: $($hits.Count) tabs are called $Close in this window"; exit 1 }
  $b = Find-Part $hits[0] ([Windows.Automation.ControlType]::Button); if (-not $b) { "STOP: this tab has no close button"; exit 1 }
  $b.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke(); "close sent to $Close"
}
