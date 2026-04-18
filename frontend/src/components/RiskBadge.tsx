import clsx from "clsx";

type RiskLevel = "Active" | "Declining" | "At-Risk" | "ACTIVE" | "DECLINING" | "AT_RISK";

interface RiskBadgeProps {
  level: RiskLevel;
}

const config: Record<string, { className: string; dot: string; label: string }> = {
  "Active":    { className: "badge-active",  dot: "bg-active",  label: "Active" },
  "Declining": { className: "badge-decline", dot: "bg-decline", label: "Declining" },
  "At-Risk":   { className: "badge-risk",    dot: "bg-risk",    label: "At-Risk" },
  "ACTIVE":    { className: "badge-active",  dot: "bg-active",  label: "Active" },
  "DECLINING": { className: "badge-decline", dot: "bg-decline", label: "Declining" },
  "AT_RISK":   { className: "badge-risk",    dot: "bg-risk",    label: "At-Risk" },
};

export function RiskBadge({ level }: RiskBadgeProps) {
  const { className, dot, label } = config[level] ?? config["Active"];
  return (
    <span className={className}>
      <span className={clsx("w-1.5 h-1.5 rounded-full", dot)} />
      {label}
    </span>
  );
}
