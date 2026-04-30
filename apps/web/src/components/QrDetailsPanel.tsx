import { Copy, ExternalLink, RefreshCcw, Trash2 } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import type { QrLink } from "../lib/api";

type Props = {
  link: QrLink | null;
  managementKey?: string | null;
  onUpdate: (url: string) => Promise<void>;
  onDelete: () => Promise<void>;
};

export function QrDetailsPanel({ link, managementKey, onUpdate, onDelete }: Props) {
  const [nextUrl, setNextUrl] = useState(link?.normalized_url ?? "");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setNextUrl(link?.normalized_url ?? "");
    setMessage(null);
    setError(null);
  }, [link?.token, link?.normalized_url]);

  async function copy(value: string) {
    await navigator.clipboard?.writeText(value);
    setMessage("Copied.");
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setMessage(null);
    setError(null);
    try {
      await onUpdate(nextUrl);
      setMessage("Destination updated.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to update destination.");
    }
  }

  if (!link) {
    return (
      <section className="panel details-panel">
        <h2>No QR selected</h2>
        <p>Create one or choose an item from history.</p>
      </section>
    );
  }

  return (
    <section className="panel details-panel">
      <h2>Link controls</h2>
      <dl>
        <dt>Token</dt>
        <dd>{link.token}</dd>
        <dt>Status</dt>
        <dd>{link.status}</dd>
        <dt>Destination</dt>
        <dd className="breakable">{link.normalized_url}</dd>
      </dl>
      <div className="button-row">
        <button type="button" onClick={() => copy(link.short_url)}>
          <Copy aria-hidden="true" />
          Copy
        </button>
        <a href={link.short_url} target="_blank" rel="noreferrer">
          <ExternalLink aria-hidden="true" />
          Open
        </a>
      </div>
      <form className="compact-form" onSubmit={submit}>
        <label>
          Update destination
          <input value={nextUrl} onChange={(event) => setNextUrl(event.target.value)} />
        </label>
        <button type="submit">
          <RefreshCcw aria-hidden="true" />
          Update
        </button>
      </form>
      <button className="danger" type="button" onClick={onDelete}>
        <Trash2 aria-hidden="true" />
        Delete QR
      </button>
      <p className="hint">{managementKey ? "Management key is stored locally for this browser." : "Local dev mode allows updates without a key."}</p>
      {error ? <p className="error">{error}</p> : null}
      {message ? <p className="success">{message}</p> : null}
    </section>
  );
}
