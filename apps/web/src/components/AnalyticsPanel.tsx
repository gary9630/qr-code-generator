import { BarChart3 } from "lucide-react";
import type { QrAnalytics } from "../lib/api";

type Props = {
  analytics: QrAnalytics | null;
};

export function AnalyticsPanel({ analytics }: Props) {
  const max = Math.max(1, ...(analytics?.scans_by_day.map((item) => item.count) ?? [1]));
  return (
    <section className="panel analytics-panel">
      <div className="panel-heading">
        <BarChart3 aria-hidden="true" />
        <div>
          <h2>Analytics</h2>
          <p>{analytics ? `${analytics.total_scans} total scans` : "Scan activity appears after redirects."}</p>
        </div>
      </div>
      <div className="mini-chart">
        {(analytics?.scans_by_day.length ? analytics.scans_by_day : [{ date: "No data", count: 0 }]).map((item) => (
          <div className="bar-row" key={item.date}>
            <span>{item.date}</span>
            <div>
              <i style={{ width: `${Math.max(4, (item.count / max) * 100)}%` }} />
            </div>
            <strong>{item.count}</strong>
          </div>
        ))}
      </div>
    </section>
  );
}

