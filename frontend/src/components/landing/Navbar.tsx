import { Sparkles } from "lucide-react"
import { Button } from "@/components/ui/button"
import "../../landing.css"

interface NavbarProps {
  onStart: () => void
}

export function Navbar({ onStart }: NavbarProps) {
  return (
    <nav className="landing-nav">
      <button className="landing-brand" type="button" onClick={onStart}>
        <Sparkles />
        SuperPicture
      </button>
      <div className="landing-links">
        <a href="#features">Features</a>
        <a href="#faq">FAQ</a>
        <Button onClick={onStart} className="nav-cta-btn">Dashboard</Button>
      </div>
    </nav>
  )
}
