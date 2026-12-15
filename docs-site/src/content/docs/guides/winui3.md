---
title: WinUI 3 foundations
description: How XAML, Windows App SDK, controls and navigation map into Windows application development.
---

WinUI 3 is Microsoft's modern native UI framework for Windows desktop apps. It uses XAML for declarative composition with managed or native application code. This page is an **illustrative documentation sample**, not an SDK project template.

## Application anatomy

Typical app structures use a `Window`, navigation and content regions, reusable `Page` views, and resource dictionaries for styling. Use built-in layout panels wherever possible rather than calculating pixel positions.

~~~xml title="Illustrative XAML layout"
<Grid RowDefinitions="Auto,*">
    <TextBlock Text="System tools" Style="{ThemeResource TitleTextBlockStyle}" />
    <NavigationView Grid.Row="1" PaneDisplayMode="Left">
        <NavigationView.MenuItems>
            <NavigationViewItem Content="Overview" Icon="Home" />
            <NavigationViewItem Content="Commands" Icon="AllApps" />
        </NavigationView.MenuItems>
    </NavigationView>
</Grid>
~~~

## Documentation patterns

| Topic | Readers need |
| --- | --- |
| Windows App SDK | Version, setup, bootstrap and packaging considerations |
| NavigationView | Pane behavior, hierarchy, selection and accessibility |
| XAML panels | Grid, StackPanel, RelativePanel and responsive layout |
| System integrations | Windowing, app lifecycle and native API boundaries |

:::caution[Framework-specific APIs]
Code copied from old UWP documentation may not translate directly to WinUI 3 desktop projects. Verify namespaces and Windows App SDK versions before reuse.
:::

Continue to the [design system](../design-system/) for the Starlight theme specification.
