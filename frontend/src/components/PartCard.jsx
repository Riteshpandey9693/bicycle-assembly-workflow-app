import { useEffect, useState } from "react";
import toast from "react-hot-toast";

import { PART_STAGES } from "../utils/constants";
import { getErrorMessage } from "../utils/getErrorMessage";
import { updateQuantity, moveNextStage } from "../services/partService";
import StatusBadge from "./StatusBadge";

function PartCard({ part, onUpdated }) {
  const [quantity, setQuantity] = useState(String(part.quantity));
  const [updatingQuantity, setUpdatingQuantity] = useState(false);
  const [progressing, setProgressing] = useState(false);

  const isCompleted = part.stage === PART_STAGES.DONE;

  useEffect(() => {
    setQuantity(String(part.quantity));
  }, [part.quantity]);

  const handleQuantityUpdate = async () => {
    const parsedQuantity = Number(quantity);

    if (!Number.isInteger(parsedQuantity) || parsedQuantity < 1) {
      toast.error("Quantity must be a positive number");
      return;
    }

    if (parsedQuantity === part.quantity) {
      return;
    }

    try {
      setUpdatingQuantity(true);
      const result = await updateQuantity(part.id, parsedQuantity);
      toast.success(result.message || "Quantity updated");
      onUpdated();
    } catch (error) {
      toast.error(getErrorMessage(error, "Failed to update quantity"));
    } finally {
      setUpdatingQuantity(false);
    }
  };

  const handleNextStage = async () => {
    if (isCompleted) {
      return;
    }

    try {
      setProgressing(true);
      const result = await moveNextStage(part.id);
      toast.success(result.message || "Part moved to next stage");
      onUpdated();
    } catch (error) {
      toast.error(getErrorMessage(error, "Failed to progress part"));
    } finally {
      setProgressing(false);
    }
  };

  return (
    <tr className="border-b border-slate-100">
      <td className="px-4 py-4 text-sm font-medium text-slate-900">{part.name}</td>
      <td className="px-4 py-4">
        <div className="flex items-center gap-2">
          <input
            type="number"
            min="1"
            value={quantity}
            onChange={(event) => setQuantity(event.target.value)}
            disabled={updatingQuantity}
            className="w-20 rounded-lg border border-slate-300 px-2 py-1.5 text-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
          />
          <button
            type="button"
            onClick={handleQuantityUpdate}
            disabled={updatingQuantity}
            className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {updatingQuantity ? "Saving..." : "Update"}
          </button>
        </div>
      </td>
      <td className="px-4 py-4">
        <StatusBadge status={part.stage} />
      </td>
      <td className="px-4 py-4 text-right">
        {isCompleted ? (
          <span className="inline-flex rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-semibold text-slate-500">
            Completed
          </span>
        ) : (
          <button
            type="button"
            onClick={handleNextStage}
            disabled={progressing}
            className="inline-flex rounded-lg bg-sky-600 px-3 py-1.5 text-sm font-medium text-white transition hover:bg-sky-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {progressing ? "Moving..." : "Next Stage"}
          </button>
        )}
      </td>
    </tr>
  );
}

export default PartCard;
