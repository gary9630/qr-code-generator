import { Download, QrCode } from "lucide-react";
import type { QrLink } from "../lib/api";
import { getQrImageUrl } from "../lib/api";

type Props = {
  link: QrLink | null;
};

export function QrPreview({ link }: Props) {
  return (
    <section className="panel preview-panel">
      <div className="preview-shell">
        {link ? (
          <img src={getQrImageUrl(link.token)} alt={`QR code for ${link.short_url}`} />
        ) : (
          <div className="empty-qr">
            <QrCode aria-hidden="true" />
          </div>
        )}
      </div>
      <div className="preview-meta">
        <h2>{link ? "Ready to share" : "Create a QR to preview"}</h2>
        <p>{link ? link.short_url : "Cat style keeps decoration outside the scannable matrix."}</p>
        {link ? (
          <a className="icon-button" href={getQrImageUrl(link.token)} download={`${link.token}.png`}>
            <Download aria-hidden="true" />
            PNG
          </a>
        ) : null}
      </div>
    </section>
  );
}

