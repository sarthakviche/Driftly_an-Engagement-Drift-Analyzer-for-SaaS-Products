import type { Metadata } from "next";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar";

export const metadata: Metadata = {
  title: "Engagement Drift Analyzer",
  description:
    "SQL-powered user engagement tracking — detect behavioral drift before users churn.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="flex min-h-screen bg-surface-50">
        <Sidebar />
        <main className="flex-1 ml-60 p-8 max-w-screen-xl">
          {children}
        </main>
      </body>
    </html>
  );
}
