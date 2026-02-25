import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CivicAI - Infrastructure Prediction System",
  description: "AI-powered infrastructure maintenance prediction platform for Tamil Nadu",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
