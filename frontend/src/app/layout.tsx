import React from 'react';
import './globals.css';

export const metadata = {
  title: 'SECURE-RAG Enterprise Platform',
  description: 'Production-grade multi-role partitioned context indexing workspace.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
