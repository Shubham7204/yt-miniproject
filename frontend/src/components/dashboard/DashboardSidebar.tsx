import { Sparkles, ImageIcon, LayoutDashboard } from "lucide-react"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarSeparator,
  SidebarTrigger,
  useSidebar,
} from "@/components/ui/sidebar"

export type View = "dashboard" | "gallery"

interface DashboardSidebarProps {
  view: View
  setView: (v: View) => void
  onBackHome: () => void
  historyCount: number
  isHistoryLoading: boolean
}

const navigation = [
  { id: "dashboard" as const, label: "Create", icon: LayoutDashboard },
  { id: "gallery" as const,   label: "Gallery",  icon: ImageIcon },
]

export function DashboardSidebar({
  view,
  setView,
  onBackHome,
  historyCount,
  isHistoryLoading,
}: DashboardSidebarProps) {
  const { isMobile, setOpenMobile } = useSidebar()

  function handleNavClick(nextView: View) {
    setView(nextView)
    if (isMobile) {
      setOpenMobile(false)
    }
  }

  return (
    <Sidebar className="sidebar-root" collapsible="offcanvas">
      {/* Brand */}
      <SidebarHeader className="sidebar-header">
        <div className="sidebar-header-row">
          <button className="sidebar-brand" type="button" onClick={onBackHome}>
            <Sparkles className="sidebar-brand-icon" />
            <span className="sidebar-brand-text">SuperPicture</span>
          </button>
          <SidebarTrigger className="sidebar-close-btn" />
        </div>
      </SidebarHeader>

      <SidebarSeparator className="sidebar-sep" />

      {/* Nav */}
      <SidebarContent className="sidebar-body">
        <SidebarGroup>
          <SidebarGroupLabel className="sidebar-group-label">Workspace</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {navigation.map((item) => (
                <SidebarMenuItem key={item.id}>
                  <SidebarMenuButton
                    isActive={view === item.id}
                    onClick={() => handleNavClick(item.id)}
                    className={`sidebar-nav-btn ${view === item.id ? "sidebar-nav-btn--active" : ""}`}
                  >
                    <item.icon className="sidebar-nav-icon" />
                    <span>{item.label}</span>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>

      {/* Footer */}
      <SidebarFooter className="sidebar-footer">
        <div className="sidebar-saved-pill">
          <Sparkles className="sidebar-saved-icon" />
          <span className="sidebar-saved-text">
            {isHistoryLoading ? "Syncing..." : `${historyCount} saved`}
          </span>
        </div>
      </SidebarFooter>
    </Sidebar>
  )
}
