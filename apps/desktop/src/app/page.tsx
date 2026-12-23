"use client";

import { LogOut } from "lucide-react";

import { BrandMark } from "@/components/BrandMark";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/useAuth";

export default function HomePage() {
  const { logout } = useAuth();

  return (
    <div className="flex min-h-screen flex-1 flex-col bg-background">
      <header className="flex items-center justify-between border-b border-border-subtle bg-surface px-6 py-3.5">
        <div className="flex items-center gap-2.5">
          <BrandMark size="sm" />
          <span className="text-sm font-semibold tracking-tight text-foreground">Meetings</span>
        </div>

        <Button variant="outline" size="sm" onClick={() => void logout()}>
          <LogOut className="size-3.5" />
          Sair
        </Button>
      </header>
    </div>
  );
}
