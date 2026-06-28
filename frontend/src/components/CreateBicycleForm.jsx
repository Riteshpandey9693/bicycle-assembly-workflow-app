import { useState } from "react";
import toast from "react-hot-toast";

import { createBicycle } from "../services/bicycleService";
import { getErrorMessage } from "../utils/getErrorMessage";

function CreateBicycleForm({ onCreated }) {
  const [name, setName] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();

    const trimmedName = name.trim();
    if (!trimmedName) {
      toast.error("Bicycle name is required");
      return;
    }

    try {
      setSubmitting(true);
      await createBicycle({ name: trimmedName });
      toast.success("Bicycle created successfully");
      setName("");
      onCreated();
    } catch (error) {
      toast.error(getErrorMessage(error, "Failed to create bicycle"));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
    >
      <h2 className="text-lg font-semibold text-slate-900">Create Bicycle</h2>
      <p className="mt-1 text-sm text-slate-500">
        Body, Wheel, and Handle parts are created automatically.
      </p>

      <div className="mt-4 flex flex-col gap-3 sm:flex-row">
        <input
          type="text"
          value={name}
          onChange={(event) => setName(event.target.value)}
          placeholder="Bicycle name (e.g. Mountain Bike)"
          maxLength={100}
          className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
        />
        <button
          type="submit"
          disabled={submitting}
          className="rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-sky-700 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {submitting ? "Creating..." : "Create Bicycle"}
        </button>
      </div>
    </form>
  );
}

export default CreateBicycleForm;
