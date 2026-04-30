import type { AdminSummary } from "../../lib/admin-api";

type Props = {
  summary: AdminSummary | null;
};

export function AdminRecentScansTable({ summary }: Props) {
  return (
    <section className="panel admin-table-panel">
      <h2>Top links</h2>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Token</th>
              <th>Destination</th>
              <th>Scans</th>
            </tr>
          </thead>
          <tbody>
            {!summary || summary.top_links_by_scan_count.length === 0 ? (
              <tr>
                <td colSpan={3}>No scans recorded yet.</td>
              </tr>
            ) : (
              summary.top_links_by_scan_count.map((item) => (
                <tr key={item.token}>
                  <td>{item.token}</td>
                  <td className="breakable">{item.normalized_url}</td>
                  <td>{item.scan_count}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}

