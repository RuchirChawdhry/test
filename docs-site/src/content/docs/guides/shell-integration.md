---
title: Shell integration
description: Windows shell entry points for tool developers and documentation authors.
---

Native-looking Windows utilities usually need more than a good XAML interface: users expect launch shortcuts, file associations, command integration and reliable settings entry points.

## Common touchpoints

| Integration | Example usage |
| --- | --- |
| URI protocol | Open a particular page using an application-specific scheme |
| Jump List | Show recent or frequent tasks from the taskbar |
| Context menu | Add an action for selected files |
| System tray | Background status and quick commands |
| Toast notifications | Surface completion or important actionable events |
| App execution aliases | Expose a friendly terminal command |

## Documentation checklist

Always explain supported Windows versions, packaging assumptions, privilege requirements, recovery behavior, and uninstall cleanup. Many shell integration APIs differ between unpackaged apps and packaged Windows App SDK applications.

:::tip[Progressive enhancement]
A shell extension should add convenience without making the core app unusable when registration fails or the user disables an integration.
:::
