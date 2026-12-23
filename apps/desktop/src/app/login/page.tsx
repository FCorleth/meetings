"use client";

import Link from "next/link";
import { zodResolver } from "@hookform/resolvers/zod";
import { Controller, useForm } from "react-hook-form";

import { AuthShell } from "@/components/AuthShell";
import { Button } from "@/components/ui/button";
import { Field, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { ApiError } from "@/core/errors";
import { useAuth } from "@/hooks/useAuth";
import { loginSchema, type LoginFormData } from "@/schemas/auth";

function getLoginErrorMessage(error: Error | null): string | null {
  if (!error) {
    return null;
  }

  if (error instanceof ApiError && error.status === 401) {
    return "E-mail ou senha inválidos.";
  }

  return "Não foi possível entrar. Verifique sua conexão e tente novamente.";
}

export default function LoginPage() {
  const { login } = useAuth();

  const form = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  function onSubmit(values: LoginFormData) {
    login.mutate(values);
  }

  const errorMessage = getLoginErrorMessage(login.error);

  return (
    <AuthShell
      subtitle="Entrar na sua conta"
      footer={
        <>
          Não tem conta?{" "}
          <Link href="/register" className="font-medium text-primary hover:text-brand-hover">
            Criar conta
          </Link>
        </>
      }
    >
      <form onSubmit={form.handleSubmit(onSubmit)} noValidate className="flex flex-col gap-5">
        <FieldGroup className="gap-4">
          <Controller
            name="email"
            control={form.control}
            render={({ field, fieldState }) => (
              <Field data-invalid={fieldState.invalid} className="gap-2">
                <FieldLabel htmlFor="login-email" className="text-text-secondary">
                  E-mail
                </FieldLabel>
                <Input
                  {...field}
                  id="login-email"
                  type="email"
                  placeholder="voce@empresa.com"
                  autoComplete="email"
                  aria-invalid={fieldState.invalid}
                />
                {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
              </Field>
            )}
          />

          <Controller
            name="password"
            control={form.control}
            render={({ field, fieldState }) => (
              <Field data-invalid={fieldState.invalid} className="gap-2">
                <FieldLabel htmlFor="login-password" className="text-text-secondary">
                  Senha
                </FieldLabel>
                <Input
                  {...field}
                  id="login-password"
                  type="password"
                  placeholder="Sua senha"
                  autoComplete="current-password"
                  aria-invalid={fieldState.invalid}
                />
                {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
              </Field>
            )}
          />
        </FieldGroup>

        {errorMessage && (
          <div
            role="alert"
            className="rounded-md border border-status-bypass/35 bg-status-bypass-soft px-3 py-2 text-sm text-status-bypass"
          >
            {errorMessage}
          </div>
        )}

        <Button type="submit" disabled={login.isPending} className="w-full">
          {login.isPending ? "Entrando..." : "Entrar"}
        </Button>
      </form>
    </AuthShell>
  );
}
