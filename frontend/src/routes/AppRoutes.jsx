import { Navigate, Route, Routes } from "react-router-dom";

import GuestRoute from "../components/GuestRoute";
import ProtectedRoute from "../components/ProtectedRoute";
import AppLayout from "../layouts/AppLayout";
import BicycleDetailsPage from "../pages/BicycleDetailsPage";
import BicycleListPage from "../pages/BicycleListPage";
import LoginPage from "../pages/LoginPage";

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<GuestRoute><LoginPage /></GuestRoute>} />

      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/bicycles" replace />} />
        <Route path="/bicycles" element={<BicycleListPage />} />
        <Route path="/bicycles/:id" element={<BicycleDetailsPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/bicycles" replace />} />
    </Routes>
  );
}

export default AppRoutes;
