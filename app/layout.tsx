import type { Metadata } from 'next';
import { getOutline } from '@/lib/content';
import { ProgressProvider } from '@/components/Progress';
import Shell from '@/components/Shell';
import './globals.css';

export const metadata: Metadata = {
  title: { default: 'SQL AI Developer', template: '%s · SQL AI Developer' },
  description:
    'A practical, lesson-by-lesson guide to DP-800 exam notes: the failure modes that show up in production, and how to design around them.',
};

// Apply the saved theme before the first paint.
const themeScript = `try{var t=localStorage.getItem('sql-ai-dev-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body>
        <ProgressProvider outline={getOutline()}>
          <Shell>{children}</Shell>
        </ProgressProvider>
      </body>
    </html>
  );
}
