import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import { useAuth } from "../context/AuthContext";

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    toast.success("Logged out successfully");
    navigate("/login");
  };

  return (
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
        <Link to="/bicycles" className="flex items-center gap-2">
          <span className="text-2xl" aria-hidden="true">
            🚲
          </span>
          <div>
            <p className="text-lg font-bold text-slate-900">Bicycle Workflow</p>
            <p className="text-xs text-slate-500">Assembly tracking system</p>
          </div>
        </Link>

        <div className="flex items-center gap-4">
          {user && (
            <p className="hidden text-sm text-slate-600 sm:block">{user.email}</p>
          )}
          <button
            type="button"
            onClick={handleLogout}
            className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
