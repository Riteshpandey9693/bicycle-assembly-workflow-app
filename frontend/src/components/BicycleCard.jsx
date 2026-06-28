import { Link } from "react-router-dom";

import { formatDate } from "../utils/formatDate";
import StatusBadge from "./StatusBadge";

function BicycleCard({ bicycle }) {
  return (
    <tr className="border-b border-slate-100 transition hover:bg-slate-50">
      <td className="px-4 py-3 text-sm font-medium text-slate-900">{bicycle.id}</td>
      <td className="px-4 py-3 text-sm text-slate-800">{bicycle.name}</td>
      <td className="px-4 py-3 text-sm text-slate-600">{formatDate(bicycle.created_at)}</td>
      <td className="px-4 py-3">
        <StatusBadge status={bicycle.status} />
      </td>
      <td className="px-4 py-3 text-right">
        <Link
          to={`/bicycles/${bicycle.id}`}
          className="inline-flex rounded-lg bg-sky-600 px-3 py-1.5 text-sm font-medium text-white transition hover:bg-sky-700"
        >
          View Details
        </Link>
      </td>
    </tr>
  );
}

export default BicycleCard;
