import type { Metadata } from 'next';
import './globals.css';
import { SiteNav } from '@/components/SiteNav';
import { SiteFooter } from '@/components/SiteFooter';

export const metadata: Metadata = {
  title: 'MotionGuru AI by Chaituverse — Imagine it. Direct it. Render it.',
  description:
    'Local-first AI video editing ecosystem, VIDEO.md reverse engineering, 30 caption styles, Three.js 3D library, and 28 procedural SFX.',
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-[#090A0F] text-[#ECEEF4] antialiased selection:bg-[#8B5CF6]/30 selection:text-white">
        <SiteNav />
        <div className="flex-1">{children}</div>
        <SiteFooter />
      </body>
    </html>
  );
}
