import type { ReactNode } from "react"
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom"
import { AppShell } from "./components/AppShell"
import { AuthProvider, useAuth } from "./context/AuthContext"
import { Bindings } from "./pages/Bindings"
import { Dashboard } from "./pages/Dashboard"
import { DataSources } from "./pages/DataSources"
import { Login } from "./pages/Login"
import { Media } from "./pages/Media"
import { PlaylistDetail } from "./pages/PlaylistDetail"
import { Playlists } from "./pages/Playlists"
import { Screens } from "./pages/Screens"
import { Templates } from "./pages/Templates"

function ProtectedLayout({ children }: { children: ReactNode }) {
  const { isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <AppShell>{children}</AppShell>
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <ProtectedLayout>
            <Dashboard />
          </ProtectedLayout>
        }
      />
      <Route
        path="/screens"
        element={
          <ProtectedLayout>
            <Screens />
          </ProtectedLayout>
        }
      />
      <Route
        path="/media"
        element={
          <ProtectedLayout>
            <Media />
          </ProtectedLayout>
        }
      />
      <Route
        path="/playlists"
        element={
          <ProtectedLayout>
            <Playlists />
          </ProtectedLayout>
        }
      />
      <Route
        path="/playlists/:id"
        element={
          <ProtectedLayout>
            <PlaylistDetail />
          </ProtectedLayout>
        }
      />
      <Route
        path="/templates"
        element={
          <ProtectedLayout>
            <Templates />
          </ProtectedLayout>
        }
      />
      <Route
        path="/data-sources"
        element={
          <ProtectedLayout>
            <DataSources />
          </ProtectedLayout>
        }
      />
      <Route
        path="/bindings"
        element={
          <ProtectedLayout>
            <Bindings />
          </ProtectedLayout>
        }
      />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
