import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import toast from "react-hot-toast";

import LoadingSpinner from "../components/LoadingSpinner";
import PartCard from "../components/PartCard";
import StatusBadge from "../components/StatusBadge";
import { getBicycleById } from "../services/bicycleService";
import { formatDate } from "../utils/formatDate";
import { getErrorMessage } from "../utils/getErrorMessage";

function BicycleDetailsPage() {
  const { id } = useParams();
  const [bicycle, setBicycle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadBicycle = useCallback(async () => {
    try {
      setError("");
      setLoading(true);
      const data = await getBicycleById(id);
      setBicycle(data);
    } catch (err) {
      const message = getErrorMessage(err, "Failed to load bicycle details");
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    loadBicycle();
  }, [loadBicycle]);

  if (loading) {
    return <LoadingSpinner label="Loading bicycle details..." />;
  }

  if (error) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center">
        <p className="text-sm text-red-700">{error}</p>
        <div className="mt-4 flex items-center justify-center gap-3">
          <Link
            to="/bicycles"
            className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-white"
          >
            Back to Dashboard
          </Link>
          <button
            type="button"
            onClick={loadBicycle}
            className="rounded-lg bg-sky-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-sky-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!bicycle) {
    return null;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link
            to="/bicycles"
            className="text-sm font-medium text-sky-600 hover:text-sky-700"
          >
            ← Back to Dashboard
          </Link>
          <h1 className="mt-2 text-2xl font-bold text-slate-900">{bicycle.name}</h1>
          <p className="mt-1 text-sm text-slate-500">
            Created on {formatDate(bicycle.created_at)}
          </p>
        </div>
        <StatusBadge status={bicycle.status} />
      </div>

      <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-lg font-semibold text-slate-900">Parts Workflow</h2>
          <p className="mt-1 text-sm text-slate-500">
            Update quantities and move each part through Procurement → Assembly → Done
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="min-w-full text-left">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3 font-semibold">Part</th>
                <th className="px-4 py-3 font-semibold">Quantity</th>
                <th className="px-4 py-3 font-semibold">Stage</th>
                <th className="px-4 py-3 font-semibold text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {bicycle.parts.map((part) => (
                <PartCard key={part.id} part={part} onUpdated={loadBicycle} />
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

export default BicycleDetailsPage;
