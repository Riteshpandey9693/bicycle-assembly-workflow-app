import { BICYCLE_STATUS, PART_STAGES } from "../utils/constants";

const STATUS_STYLES = {
  [BICYCLE_STATUS.DONE]: "bg-emerald-100 text-emerald-800 ring-emerald-200",
  [BICYCLE_STATUS.IN_PROGRESS]: "bg-amber-100 text-amber-800 ring-amber-200",
  [PART_STAGES.PROCUREMENT]: "bg-blue-100 text-blue-800 ring-blue-200",
  [PART_STAGES.ASSEMBLY]: "bg-violet-100 text-violet-800 ring-violet-200",
  [PART_STAGES.DONE]: "bg-emerald-100 text-emerald-800 ring-emerald-200",
};

function StatusBadge({ status }) {
  const style =
    STATUS_STYLES[status] || "bg-slate-100 text-slate-700 ring-slate-200";

  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${style}`}
    >
      {status}
    </span>
  );
}

export default StatusBadge;
