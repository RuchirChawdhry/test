import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: 'https://ruchirchawdhry.github.io',
  base: '/test',
  output: 'static',
  integrations: [
    starlight({
      title: 'Windows Toolkit',
      description: 'Windows development and tooling, documented with a Fluent-inspired Starlight design.',
      favicon: '/favicon.svg',
      pagefind: true,
      expressiveCode: {
        // Native Expressive Code frame engine; keep working copy buttons and highlighting.
        themes: ['dark-plus', 'light-plus'],
        styleOverrides: {
          borderRadius: '11px',
          borderWidth: '1px',
          borderColor: 'var(--win-code-border)',
          codeBackground: 'var(--win-code-bg)',
          codeForeground: 'var(--win-code-ink)',
          codeFontFamily: "'Cascadia Code', 'Cascadia Mono', Consolas, monospace",
          codeFontSize: '0.89rem',
          codeLineHeight: '1.7',
          codePaddingBlock: '1.15rem',
          codePaddingInline: '1.2rem',
          uiFontFamily: "'Segoe UI Variable', 'Segoe UI', system-ui, sans-serif",
          uiFontSize: '0.8rem',
          uiPaddingBlock: '0.3rem',
          uiPaddingInline: '1rem',
          focusBorder: 'var(--win-code-accent)',
          frames: {
            editorTabBarBackground: 'var(--win-code-tabbar)',
            editorTabBarBorderColor: 'var(--win-code-border)',
            editorTabBarBorderBottomColor: 'var(--win-code-border)',
            editorActiveTabBackground: 'var(--win-code-tab)',
            editorActiveTabForeground: 'var(--win-code-ink)',
            editorActiveTabBorderColor: 'transparent',
            editorActiveTabIndicatorHeight: '2px',
            editorActiveTabIndicatorTopColor: 'var(--win-code-accent)',
            editorActiveTabIndicatorBottomColor: 'transparent',
            editorTabBorderRadius: '8px',
            editorTabsMarginBlockStart: '6px',
            editorTabsMarginInlineStart: '10px',
            terminalBackground: 'var(--win-code-bg)',
            terminalTitlebarBackground: 'var(--win-code-tabbar)',
            terminalTitlebarForeground: 'var(--win-code-ink)',
            terminalTitlebarBorderBottomColor: 'var(--win-code-border)',
            terminalTitlebarDotsOpacity: '0',
            shadowColor: 'transparent',
          },
        },
      },
      customCss: ['./src/styles/fluent.css'],
      social: [{ icon: 'github', label: 'GitHub repository', href: 'https://github.com/RuchirChawdhry/test' }],
      editLink: { baseUrl: 'https://github.com/RuchirChawdhry/test/edit/main/docs-site/' },
      sidebar: [
        { label: 'Getting started', items: [
          { label: 'Overview', slug: 'index' },
          { label: 'Design system', slug: 'design-system' },
        ] },
        { label: 'Windows application guides', items: [
          { label: 'WinUI 3 foundations', slug: 'guides/winui3' },
          { label: 'Windows Search & USN', slug: 'guides/file-search' },
          { label: 'Shell integration', slug: 'guides/shell-integration' },
        ] },
        { label: 'Reference', items: [
          { label: 'PowerShell recipes', slug: 'reference/powershell' },
        ] },
      ],
    }),
  ],
});
