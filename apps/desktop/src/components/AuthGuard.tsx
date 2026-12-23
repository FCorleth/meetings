"use client";

import { useAuth } from "@/hooks/useAuth";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

const PUBLIC_ROUTES = ["/login", "/register"];

export function AuthGuard({ children }: { children: React.ReactNode }) {
  const { session } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const isLoading = session.isLoading;
  const isAuthenticated = session.data;
  const isPublicRoutes = PUBLIC_ROUTES.includes(pathname);

  useEffect(() => {
    if (isLoading) return;

    if (!isAuthenticated && !isPublicRoutes) {
      router.replace("/login");
    } else if (isAuthenticated && isPublicRoutes) {
      router.replace("/");
    }
  }, [isLoading, isAuthenticated, isPublicRoutes, router]);

  if (isLoading) {
    return <>Carregando...</>;
  }

  if ((!isAuthenticated && !isPublicRoutes) || (isAuthenticated && isPublicRoutes)) {
    return null;
  }

  return <>{children}</>;
}
