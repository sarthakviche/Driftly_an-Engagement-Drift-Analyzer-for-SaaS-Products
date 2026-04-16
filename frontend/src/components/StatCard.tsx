import clsx from "clsx";

interface StatCardProps {
  label: string;
  value: number | string;
  subtitle?: string;
  variant?: "default" | "active" | "decline" | "risk";
}

const variantStyles = {
  default:  "border-surface-200",
  active:   "border-l-4 border-l-active",
  decline:  "border-l-4 border-l-decline",
  risk:     "border-l-4 border-l-risk",
};

const valueStyles = {
  default:  "text-surface-900",
  active:   "text-active",
  decline:  "text-decline",
  risk:     "text-risk",
};

export function StatCard({ label, value, subtitle, variant = "default" }: StatCardProps) {
  return (
    <div className={clsx("card p-5", variantStyles[variant])}>
      <p className="text-xs font-semibold text-surface-500 uppercase tracking-wider">{label}</p>
      <p className={clsx("text-3xl font-bold mt-1.5", valueStyles[variant])}>{value}</p>
      {subtitle && <p className="text-xs text-surface-400 mt-1">{subtitle}</p>}
    </div>
  );
}
