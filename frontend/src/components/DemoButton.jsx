import { useState } from "react";
import { Play } from "lucide-react";
import { startDemo } from "../services/api";

export default function DemoButton({ role, onLogin }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const admin = role === "admin";

  async function openDemo() {
    setBusy(true);
    setError("");
    try {
      onLogin(await startDemo(role));
    } catch (err) {
      setError(err.response?.data?.detail || "Demo unavailable. Please try again.");
      setBusy(false);
    }
  }

  return (
    <div className="mt-4 text-center">
      <button type="button" disabled={busy} onClick={openDemo}
        className={`flex w-full items-center justify-center gap-2 rounded-xl border px-4 py-3 font-semibold disabled:opacity-60 ${admin
          ? "border-blue-200 bg-blue-50 text-blue-800 hover:bg-blue-100"
          : "border-emerald-200 bg-emerald-50 text-emerald-800 hover:bg-emerald-100"}`}>
        <Play size={16} />
        {busy ? "Preparing sample data..." : admin ? "Explore Admin Demo" : "Explore Student Demo"}
      </button>
      <p className="mt-2 text-xs text-slate-500">Sample data only. No sign-in required.</p>
      {error && <p role="alert" className="mt-2 text-sm text-red-700">{error}</p>}
    </div>
  );
}
