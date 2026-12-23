import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "cn";

const badgeVariants = cva(
  "inline-flex h-6 shrink-0 items-center gap-1.5 rounded-full border border-transparent px-2.5 text-xs font-medium whitespace-nowrap select-none",
  {
    variants: {
      variant: {
        live: "bg-status-live-soft text-status-live",
        voice: "bg-status-voice-soft text-status-voice",
        warning: "bg-status-warning-soft text-status-warning",
        bypass: "bg-status-bypass-soft text-status-bypass",
        neutral: "border-border bg-surface-elevated text-text-secondary",
      },
    },
    defaultVariants: {
      variant: "neutral",
    },
  },
);

type BadgeProps = React.ComponentProps<"span"> & VariantProps<typeof badgeVariants>;

function Badge({ className, variant = "neutral", ...props }: BadgeProps) {
  return (
    <span data-slot="badge" className={cn(badgeVariants({ variant, className }))} {...props} />
  );
}

export { Badge, badgeVariants };
