import { Link2, MousePointerClick, ShieldCheck, TimerOff } from "lucide-react";
import type { AdminSummary } from "../../lib/admin-api";

type Props = {
  summary: AdminSummary | null;
};

export function AdminSummaryCards({ summary }: Props) {
  const cards = [
    { label: "Total links", value: summary?.total_links ?? 0, icon: Link2 },
    { label: "Total scans", value: summary?.total_scans ?? 0, icon: MousePointerClick },
    { label: "Active links", value: summary?.active_links ?? 0, icon: ShieldCheck },
    { label: "Expired links", value: summary?.expired_links ?? 0, icon: TimerOff }
  ];
  return (
    <div className="admin-cards">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <section className="metric-panel" key={card.label}>
            <Icon aria-hidden="true" />
            <span>{card.label}</span>
            <strong>{card.value.toLocaleString()}</strong>
          </section>
        );
      })}
    </div>
  );
}

