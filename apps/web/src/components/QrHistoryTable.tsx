import type { StoredQrLink } from "../lib/storage";

type Props = {
  links: StoredQrLink[];
  onSelect: (link: StoredQrLink) => void;
};

export function QrHistoryTable({ links, onSelect }: Props) {
  return (
    <section className="history-section">
      <h2>Local history</h2>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Token</th>
              <th>Destination</th>
              <th>Status</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {links.length === 0 ? (
              <tr>
                <td colSpan={4}>No QR codes in this browser yet.</td>
              </tr>
            ) : (
              links.map((link) => (
                <tr key={link.token}>
                  <td>{link.token}</td>
                  <td className="breakable">{link.normalized_url}</td>
                  <td>{link.status}</td>
                  <td>
                    <button type="button" onClick={() => onSelect(link)}>
                      Select
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}

