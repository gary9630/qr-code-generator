type Props = {
  token?: string;
};

export function AdminQrDetailDrawer({ token }: Props) {
  if (!token) return null;
  return (
    <aside className="detail-drawer">
      <h2>{token}</h2>
      <p>Token-level analytics are available from the admin API for deeper review.</p>
    </aside>
  );
}

