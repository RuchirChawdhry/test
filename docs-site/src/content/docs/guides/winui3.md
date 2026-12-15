---
title: WinUI 3 foundations
description: How XAML, Windows App SDK, controls and navigation map into Windows application development.
---

WinUI 3 is Microsoft's modern native UI framework for Windows desktop apps. It uses XAML for declarative composition with managed or native application code. This page is an **illustrative documentation sample**, not an SDK project template.

## Application anatomy

Typical app structures use a `Window`, navigation and content regions, reusable `Page` views, and resource dictionaries for styling. Use built-in layout panels wherever possible rather than calculating pixel positions.

The example below should feel like opening an actual XAML file in a Windows code editor. The filename appears in the editor-style tab above the code.

~~~xml title="MainPage.xaml" frame="code"
<Page
    x:Class="Toolkit.Views.MainPage"
    xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
    xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml">
    <Grid RowDefinitions="Auto,*">
        <TextBlock Text="System tools"
                   Style="{ThemeResource TitleTextBlockStyle}" />
        <NavigationView Grid.Row="1" PaneDisplayMode="Left">
            <NavigationView.MenuItems>
                <NavigationViewItem Content="Overview" Icon="Home" />
                <NavigationViewItem Content="Commands" Icon="AllApps" />
            </NavigationView.MenuItems>
        </NavigationView>
    </Grid>
</Page>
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
