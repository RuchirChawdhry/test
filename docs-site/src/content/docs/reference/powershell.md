---
title: PowerShell reference
description: Practical Windows command examples and reference table styling.
---

This page stress-tests code blocks, tabular data, admonitions and inline command references under both Starlight appearance themes.

## Inspect processes

~~~powershell title="Top processes by working set"
Get-Process |
  Sort-Object WorkingSet64 -Descending |
  Select-Object -First 10 ProcessName, Id, WorkingSet64
~~~

## Find a command

~~~powershell title="Commands for Windows services"
Get-Command -Noun Service | Select-Object Name, Source
~~~

## List scheduled tasks

~~~powershell title="Visible scheduled tasks"
Get-ScheduledTask |
  Select-Object -First 20 TaskName, TaskPath, State
~~~

## Quick reference

| Cmdlet | Purpose |
| --- | --- |
| `Get-Process` | Retrieve process information |
| `Get-Service` | Inspect Windows service status |
| `Get-ScheduledTask` | List registered scheduled tasks |
| `Get-Command` | Discover available PowerShell commands |

:::note
Some platform commands are Windows-only, and PowerShell output can vary with the module and session privilege level.
:::
