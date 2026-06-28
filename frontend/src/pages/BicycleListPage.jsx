import { useCallback, useEffect, useState } from "react";
import toast from "react-hot-toast";

import BicycleCard from "../components/BicycleCard";
import CreateBicycleForm from "../components/CreateBicycleForm";
import LoadingSpinner from "../components/LoadingSpinner";
import { getBicycles } from "../services/bicycleService";
import { getErrorMessage } from "../utils/getErrorMessage";

function BicycleListPage() {
  const [bicycles, setBicycles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadBicycles = useCallback(async () => {
    try {
      setError("");
      setLoading(true);
      const data = await getBicycles();
      setBicycles(data);
    } catch (err) {
      const message = getErrorMessage(err, "Failed to load bicycles");
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadBicycles();
  }, [loadBicycles]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Bicycle Dashboard</h1>
        <p className="mt-1 text-sm text-slate-500">
          Track assembly progress across all bicycles
        </p>
      </div>

      <CreateBicycleForm onCreated={loadBicycles} />

      <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-lg font-semibold text-slate-900">All Bicycles</h2>
        </div>

        {loading ? (
          <LoadingSpinner label="Loading bicycles..." />
        ) : error ? (
          <div className="p-6 text-center">
            <p className="text-sm text-red-600">{error}</p>
            <button
              type="button"
              onClick={loadBicycles}
              className="mt-3 rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Retry
            </button>
          </div>
        ) : bicycles.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">
            No bicycles yet. Create your first bicycle above.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-left">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3 font-semibold">ID</th>
                  <th className="px-4 py-3 font-semibold">Name</th>
                  <th className="px-4 py-3 font-semibold">Created Date</th>
                  <th className="px-4 py-3 font-semibold">Status</th>
                  <th className="px-4 py-3 font-semibold text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {bicycles.map((bicycle) => (
                  <BicycleCard key={bicycle.id} bicycle={bicycle} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default BicycleListPage;
