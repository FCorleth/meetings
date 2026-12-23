import type { ReactNode } from "react";

import { BrandMark } from "@/components/BrandMark";

type AuthShellProps = {
  subtitle: string;
  children: ReactNode;
  footer: ReactNode;
};

export function AuthShell({ subtitle, children, footer }: AuthShellProps) {
  return (
    <main className="bg-auth-glow flex min-h-screen flex-1 flex-col items-center justify-center bg-background px-6 py-12">
      <div className="flex w-full max-w-[360px] flex-col items-center">
        <BrandMark size="lg" className="mb-5" />
        <h1 className="text-2xl font-semibold tracking-tight text-foreground">Meetings</h1>
        <p className="mt-1.5 text-sm text-muted-foreground">{subtitle}</p>

        <div className="mt-7 w-full">{children}</div>

        <div className="mt-6 text-center text-sm text-muted-foreground">{footer}</div>
      </div>
    </main>
  );
}
