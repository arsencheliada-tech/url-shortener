import { useState } from "react";
import type { Link } from "./api";

type Props = {
  link: Link;
  isSelected: boolean;
  onSelect: () => void;
  onDelete: () => void;
};

export const LinkRow = ({ link, isSelected, onSelect, onDelete }: Props) => {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    await navigator.clipboard.writeText(link.short_url);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <tr className={isSelected ? "selected" : undefined}>
      <td>
        <a href={link.short_url} target="_blank" rel="noreferrer">
          {link.short_url}
        </a>
        <button className="ghost" onClick={copy}>
          {copied ? "Copied" : "Copy"}
        </button>
      </td>
      <td className="target" title={link.target_url}>
        {link.target_url}
      </td>
      <td>{link.clicks}</td>
      <td>{link.expires_at ? new Date(link.expires_at).toLocaleString() : "never"}</td>
      <td className="actions">
        <button className="ghost" onClick={onSelect}>
          Stats
        </button>
        <button className="danger" onClick={onDelete}>
          Delete
        </button>
      </td>
    </tr>
  );
};
