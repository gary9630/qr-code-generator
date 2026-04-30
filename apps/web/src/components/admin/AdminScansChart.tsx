type Props = {
  points: Array<{ date: string; count: number }>;
};

export function AdminScansChart({ points }: Props) {
  const max = Math.max(1, ...points.map((point) => point.count));
  return (
    <section className="panel chart-panel">
      <h2>Scans by day</h2>
      <div className="chart-bars" aria-label="Scans by day chart">
        {points.map((point) => (
          <div className="chart-column" key={point.date}>
            <span style={{ height: `${Math.max(8, (point.count / max) * 160)}px` }} />
            <small>{point.date.slice(5)}</small>
          </div>
        ))}
      </div>
    </section>
  );
}

