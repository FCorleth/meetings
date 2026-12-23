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
import { registerSchema, type RegisterFormData } from "@/schemas/auth";

function getRegisterErrorMessage(error: Error | null): string | null {
  if (!error) {
    return null;
  }

  if (error instanceof ApiError && error.status === 409) {
    return "Este e-mail já está cadastrado.";
  }

  return "Não foi possível criar sua conta. Tente novamente.";
}

export default function RegisterPage() {
  const { register } = useAuth();

  const form = useForm<RegisterFormData>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      username: "",
      email: "",
      password: "",
    },
  });

  function onSubmit(values: RegisterFormData) {
    register.mutate(values);
  }

  const errorMessage = getRegisterErrorMessage(register.error);

  return (
    <AuthShell
      subtitle="Criar sua conta"
      footer={
        <>
          Já tem conta?{" "}
          <Link href="/login" className="font-medium text-primary hover:text-brand-hover">
            Entrar
          </Link>
        </>
      }
    >
      <form onSubmit={form.handleSubmit(onSubmit)} noValidate className="flex flex-col gap-5">
        <FieldGroup className="gap-4">
          <Controller
            name="username"
            control={form.control}
            render={({ field, fieldState }) => (
              <Field data-invalid={fieldState.invalid} className="gap-2">
                <FieldLabel htmlFor="register-username" className="text-text-secondary">
                  Nome completo
                </FieldLabel>
                <Input
                  {...field}
                  id="register-username"
                  type="text"
                  placeholder="Seu nome"
                  autoComplete="name"
                  aria-invalid={fieldState.invalid}
                />
                {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
              </Field>
            )}
          />

          <Controller
            name="email"
            control={form.control}
            render={({ field, fieldState }) => (
              <Field data-invalid={fieldState.invalid} className="gap-2">
                <FieldLabel htmlFor="register-email" className="text-text-secondary">
                  E-mail
                </FieldLabel>
                <Input
                  {...field}
                  id="register-email"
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
                <FieldLabel htmlFor="register-password" className="text-text-secondary">
                  Senha
                </FieldLabel>
                <Input
                  {...field}
                  id="register-password"
                  type="password"
                  placeholder="Mínimo de 8 caracteres"
                  autoComplete="new-password"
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

        <Button type="submit" disabled={register.isPending} className="w-full">
          {register.isPending ? "Criando conta..." : "Criar conta"}
        </Button>
      </form>
    </AuthShell>
  );
}
