import { redirect } from "next/navigation";

import { AppNav } from "@/components/AppNav";
import { getSessionToken } from "@/lib/auth";

export const metadata = { title: "Metrika — Panel" };

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  return (
    <div className="flex min-h-screen" style={{ background: "var(--bg)" }}>
      <AppNav />
      <div className="min-w-0 flex-1">{children}</div>
    </div>
  );
}
