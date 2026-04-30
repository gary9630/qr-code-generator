import { Calendar, Paintbrush, Wand2 } from "lucide-react";
import { FormEvent, useState } from "react";
import type { QrLink, QrStyle } from "../lib/api";

const defaultStyle: QrStyle = {
  theme: "cat",
  foreground: "#1f2937",
  background: "#fff7ed",
  accent: "#f97316"
};

type Props = {
  onCreate: (input: { url: string; expires_at?: string | null; style: QrStyle }) => Promise<QrLink>;
};

export function QrCreateForm({ onCreate }: Props) {
  const [url, setUrl] = useState("https://example.com");
  const [expiresAt, setExpiresAt] = useState("");
  const [style, setStyle] = useState<QrStyle>(defaultStyle);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (!url.trim()) {
      setError("Enter a URL before creating a QR code.");
      return;
    }
    setLoading(true);
    try {
      await onCreate({
        url,
        expires_at: expiresAt ? new Date(expiresAt).toISOString() : null,
        style
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create QR code.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="panel form-panel" onSubmit={submit}>
      <div className="panel-heading">
        <Wand2 aria-hidden="true" />
        <div>
          <h2>Create dynamic QR</h2>
          <p>Point the code at a short URL that can change later.</p>
        </div>
      </div>
      <label>
        Destination URL
        <input value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://example.com" />
      </label>
      <label>
        <span className="inline-label">
          <Calendar aria-hidden="true" />
          Expiration
        </span>
        <input type="datetime-local" value={expiresAt} onChange={(event) => setExpiresAt(event.target.value)} />
      </label>
      <fieldset>
        <legend>
          <Paintbrush aria-hidden="true" />
          Style
        </legend>
        <div className="segmented">
          {(["cat", "classic"] as const).map((theme) => (
            <button
              type="button"
              key={theme}
              className={style.theme === theme ? "selected" : ""}
              onClick={() => setStyle({ ...style, theme })}
            >
              {theme === "cat" ? "Cat" : "Classic"}
            </button>
          ))}
        </div>
        <div className="swatches">
          {(["foreground", "background", "accent"] as const).map((key) => (
            <label key={key}>
              {key}
              <input
                type="color"
                value={style[key]}
                onChange={(event) => setStyle({ ...style, [key]: event.target.value })}
              />
            </label>
          ))}
        </div>
      </fieldset>
      {error ? <p className="error">{error}</p> : null}
      <button className="primary-action" type="submit" disabled={loading}>
        {loading ? "Creating..." : "Create QR"}
      </button>
    </form>
  );
}

