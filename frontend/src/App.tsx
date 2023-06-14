import { useEffect, useState } from "react";
import { api, type Link } from "./api";
import { CreateForm } from "./CreateForm";
import { LinkRow } from "./LinkRow";
import { StatsPanel } from "./StatsPanel";

export const App = () => {
  const [links, setLinks] = useState<Link[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = () => api.list().then(setLinks).catch((e: Error) => setError(e.message));

  useEffect(() => {
    refresh();
  }, []);

  const remove = async (code: string) => {
    await api.remove(code);
    if (selected === code) setSelected(null);
    refresh();
  };

  return (
    <main className="container">
      <h1>URL Shortener</h1>
      <CreateForm onCreated={refresh} />
      {error && <p className="error">{error}</p>}

      <table className="links">
        <thead>
          <tr>
            <th>Short link</th>
            <th>Target</th>
            <th>Clicks</th>
            <th>Expires</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {links.map((link) => (
            <LinkRow
              key={link.code}
              link={link}
              isSelected={selected === link.code}
              onSelect={() => setSelected(link.code)}
              onDelete={() => remove(link.code)}
            />
          ))}
          {links.length === 0 && (
            <tr>
              <td colSpan={5} className="empty">
                No links yet
              </td>
            </tr>
          )}
        </tbody>
      </table>

      {selected && <StatsPanel code={selected} onClose={() => setSelected(null)} />}
    </main>
  );
};
