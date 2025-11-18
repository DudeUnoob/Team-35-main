import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { NotificationProvider } from "./contexts/NotificationContext";
import { AuthProvider } from "./contexts/AuthContext";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { Navigation } from "./components/dashboard/Navigation";
import Overview from "./pages/Overview";
import Demographics from "./pages/Demographics";
import HealthOutcomes from "./pages/HealthOutcomes";
import Notifications from "./pages/Notifications";
import MLInsights from "./pages/MLInsights";
import Login from "./pages/Login";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <AuthProvider>
        <NotificationProvider>
          <Toaster />
          <Sonner />
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route
                path="/"
                element={
                  <ProtectedRoute>
                    <Navigation />
                    <Overview />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/demographics"
                element={
                  <ProtectedRoute>
                    <Navigation />
                    <Demographics />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/outcomes"
                element={
                  <ProtectedRoute>
                    <Navigation />
                    <HealthOutcomes />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/notifications"
                element={
                  <ProtectedRoute>
                    <Navigation />
                    <Notifications />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/ml-insights"
                element={
                  <ProtectedRoute>
                    <Navigation />
                    <MLInsights />
                  </ProtectedRoute>
                }
              />
              {/* ADD ALL CUSTOM ROUTES ABOVE THE CATCH-ALL "*" ROUTE */}
              <Route path="*" element={<NotFound />} />
            </Routes>
          </BrowserRouter>
        </NotificationProvider>
      </AuthProvider>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
