import { useState, type FormEvent } from "react";
import { api } from "./api";

type Props = { onCreated: () => void };

export const CreateForm = ({ onCreated }: Props) => {
  const [url, setUrl] = useState("");
  const [alias, setAlias] = useState("");
  const [expiresAt, setExpiresAt] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setIsSaving(true);
    try {
      await api.create({
        url,
        alias: alias || undefined,
        expires_at: expiresAt ? new Date(expiresAt).toISOString() : undefined,
      });
      setUrl("");
      setAlias("");
      setExpiresAt("");
      onCreated();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <form className="create" onSubmit={submit}>
      <input
        type="url"
        required
        placeholder="https://very-long-link.com/..."
        value={url}
        onChange={(e) => setUrl(e.target.value)}
      />
      <input placeholder="Custom alias (optional)" value={alias} onChange={(e) => setAlias(e.target.value)} />
      <input type="datetime-local" value={expiresAt} onChange={(e) => setExpiresAt(e.target.value)} />
      <button disabled={isSaving}>{isSaving ? "Saving..." : "Shorten"}</button>
      {error && <p className="error">{error}</p>}
    </form>
  );
};
