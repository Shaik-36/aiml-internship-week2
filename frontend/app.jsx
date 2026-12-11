const { useState, useEffect, useCallback } = React;

// This page can be served from the root of a server on your laptop, or from
// inside a proxied path in Colab. Working out the base from where the page
// actually landed means the same file works in both places.
const PATH = window.location.pathname;
const BASE = PATH.endsWith("/") ? PATH : PATH.replace(/[^/]*$/, "");

async function api(path, options) {
  const response = await fetch(BASE + "api/" + path, options);
  if (!response.ok) {
    let detail = response.statusText;
    try { detail = (await response.json()).detail || detail; } catch (e) { /* not json */ }
    throw new Error(response.status + ": " + detail);
  }
  return response.json();
}

function Stats() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api("stats").then(setStats).catch((e) => setError(e.message));
  }, []);

  if (error) {
    return (
      <div className="stats missing">
        <strong>The dashboard is not working.</strong>
        <span>GET /api/stats said "{error}". There is a note in backend/app/main.py
        about adding that route. That is your job this week.</span>
      </div>
    );
  }
  if (!stats) return <div className="stats">Counting...</div>;

  return (
    <div className="stats">
      <div className="tile"><b>{stats.total}</b><span>tickets</span></div>
      {Object.entries(stats.by_status || {}).map(([k, v]) => (
        <div className="tile" key={k}><b>{v}</b><span>{k}</span></div>
      ))}
    </div>
  );
}

function NewTicketForm({ onCreated }) {
  const [title, setTitle] = useState("");
  const [body, setBody] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("tickets", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, body }),
      });
      setTitle("");
      setBody("");
      onCreated();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="new-ticket" onSubmit={submit}>
      <input
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="What is the problem?"
        required
      />
      <textarea
        value={body}
        onChange={(e) => setBody(e.target.value)}
        placeholder="Any detail that would help (optional)"
        rows="2"
      />
      <button type="submit" disabled={busy || title.trim().length < 3}>
        {busy ? "Saving..." : "Raise ticket"}
      </button>
      {error && <p className="error">{error}</p>}
    </form>
  );
}

function TicketRow({ ticket, onChanged }) {
  async function setStatus(status) {
    await api("tickets/" + ticket.id, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
    onChanged();
  }

  async function retriage() {
    await api("tickets/" + ticket.id + "/retriage", { method: "POST" });
    onChanged();
  }

  return (
    <tr>
      <td className="id">{ticket.id}</td>
      <td>
        <div className="title">{ticket.title}</div>
        {ticket.body && <div className="body">{ticket.body}</div>}
      </td>
      <td><span className={"pill cat-" + ticket.category}>{ticket.category}</span></td>
      <td><span className={"pill pri-" + ticket.priority}>{ticket.priority}</span></td>
      <td className="by">{ticket.triaged_by}</td>
      <td>
        <select value={ticket.status} onChange={(e) => setStatus(e.target.value)}>
          <option value="open">open</option>
          <option value="pending">pending</option>
          <option value="closed">closed</option>
        </select>
      </td>
      <td><button className="link" onClick={retriage}>re-triage</button></td>
    </tr>
  );
}

function App() {
  const [tickets, setTickets] = useState([]);
  const [filter, setFilter] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(() => {
    setLoading(true);
    api("tickets" + (filter ? "?status=" + filter : ""))
      .then((data) => { setTickets(data); setError(null); })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [filter]);

  useEffect(() => { load(); }, [load]);

  return (
    <div className="page">
      <header>
        <h1>Ticket Triage Desk</h1>
        <p>Every new ticket is sorted into a category by the backend before it is saved.</p>
      </header>

      <Stats />
      <NewTicketForm onCreated={load} />

      <div className="toolbar">
        <label>Show</label>
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">everything</option>
          <option value="open">open</option>
          <option value="pending">pending</option>
          <option value="closed">closed</option>
        </select>
        <span className="count">{tickets.length} shown</span>
        <button className="link" onClick={load}>reload</button>
      </div>

      {error && <p className="error">Could not load tickets. {error}</p>}
      {loading && <p className="loading">Loading...</p>}

      <table>
        <thead>
          <tr>
            <th>id</th><th>ticket</th><th>category</th>
            <th>priority</th><th>sorted by</th><th>status</th><th></th>
          </tr>
        </thead>
        <tbody>
          {tickets.map((t) => (
            <TicketRow key={t.id} ticket={t} onChanged={load} />
          ))}
        </tbody>
      </table>
      {!loading && tickets.length === 0 && <p className="loading">No tickets match that filter.</p>}
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
