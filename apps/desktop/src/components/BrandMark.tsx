import { AudioWaveform } from "lucide-react";
import { cn } from "cn";

type BrandMarkProps = {
  size?: "sm" | "md" | "lg";
  className?: string;
};

const SIZE_CLASSES = {
  sm: { box: "size-7 rounded-md", icon: "size-4" },
  md: { box: "size-9 rounded-lg", icon: "size-5" },
  lg: { box: "size-11 rounded-xl", icon: "size-6" },
} as const;

export function BrandMark({ size = "md", className }: BrandMarkProps) {
  const styles = SIZE_CLASSES[size];

  return (
    <div
      className={cn(
        "inline-flex items-center justify-center bg-primary text-primary-foreground shadow-sm shadow-primary/30",
        styles.box,
        className,
      )}
    >
      <AudioWaveform className={styles.icon} strokeWidth={2.2} />
    </div>
  );
}
