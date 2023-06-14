import { useEffect, useState } from "react";
import { api, type LinkStats } from "./api";

type Props = { code: string; onClose: () => void };

export const StatsPanel = ({ code, onClose }: Props) => {
  const [stats, setStats] = useState<LinkStats | null>(null);

  useEffect(() => {
    api.stats(code).then(setStats);
  }, [code]);

  if (!stats) return null;
  const maxDaily = Math.max(1, ...stats.daily.map((d) => d.clicks));

  return (
    <section className="stats">
      <header>
        <h2>/{stats.code}</h2>
        <button className="ghost" onClick={onClose}>
          Close
        </button>
      </header>
      <div className="stats-grid">
        <img src={api.qrUrl(code)} alt="QR code" width={160} height={160} />
        <div>
          <p>
            <strong>{stats.clicks}</strong> clicks in total
          </p>
          <h3>By day</h3>
          {stats.daily.length === 0 && <p className="empty">No clicks yet</p>}
          {stats.daily.map((day) => (
            <div key={day.date} className="bar-row">
              <span>{day.date}</span>
              <div className="bar" style={{ width: `${(day.clicks / maxDaily) * 100}%` }} />
              <span>{day.clicks}</span>
            </div>
          ))}
          <h3>Top referrers</h3>
          <ul>
            {stats.top_referrers.map(([referrer, count]) => (
              <li key={referrer}>
                {referrer}: {count}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
};
