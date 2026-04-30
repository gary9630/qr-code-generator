import type { AdminQrList } from "../../lib/admin-api";

type Props = {
  list: AdminQrList | null;
  onSearch: (value: string) => void;
};

export function AdminQrLinksTable({ list, onSearch }: Props) {
  return (
    <section className="panel admin-table-panel">
      <div className="table-toolbar">
        <h2>QR links</h2>
        <input placeholder="Search token or URL" onChange={(event) => onSearch(event.target.value)} />
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Token</th>
              <th>Destination</th>
              <th>Status</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {!list || list.items.length === 0 ? (
              <tr>
                <td colSpan={4}>No matching QR links.</td>
              </tr>
            ) : (
              list.items.map((item) => (
                <tr key={item.token}>
                  <td>{item.token}</td>
                  <td className="breakable">{item.normalized_url}</td>
                  <td>{item.status}</td>
                  <td>{new Date(item.created_at).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}

