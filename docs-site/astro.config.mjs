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
