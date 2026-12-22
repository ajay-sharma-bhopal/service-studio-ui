# Module tabs of one Service Studio window through UI Automation (no pointer, no focus). ss_tabs.ps1 <window handle> [index to select]
param([long]$Window, [string]$Index = "")
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$root = [Windows.Automation.AutomationElement]::FromHandle([IntPtr]$Window); $top = $root.Current.BoundingRectangle.Y
$tabs = New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::TabItem)
$i = 0
foreach ($t in $root.FindAll([Windows.Automation.TreeScope]::Descendants, $tabs)) {
  if ($t.Current.BoundingRectangle.Y - $top -gt 60) { continue }
  $p = $t.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern)
  if ($Index -eq "") { "{0} {1} {2}" -f $i, $t.Current.Name, $(if ($p.Current.IsSelected) { "(selected)" }) } elseif ("$i" -eq $Index) { $p.Select(); "selected $i" }
  $i++
}
