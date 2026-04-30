import { useEffect, useState } from "react"
import { LandingPage } from "./components/landing/LandingPage"
import { DashboardApp } from "./components/dashboard/DashboardApp"

function App() {
  const [page, setPage] = useState<"landing" | "dashboard">(() =>
    window.location.hash.replace("#", "") === "dashboard" ? "dashboard" : "landing",
  )

  useEffect(() => {
    const syncRoute = () => {
      setPage(window.location.hash.replace("#", "") === "dashboard" ? "dashboard" : "landing")
    }
    window.addEventListener("hashchange", syncRoute)
    return () => window.removeEventListener("hashchange", syncRoute)
  }, [])

  function goToDashboard() {
    window.location.hash = "dashboard"
    setPage("dashboard")
  }

  function goToLanding() {
    window.location.hash = ""
    setPage("landing")
  }

  return page === "dashboard" ? (
    <DashboardApp onBackHome={goToLanding} />
  ) : (
    <LandingPage onStart={goToDashboard} />
  )
}

export default App
