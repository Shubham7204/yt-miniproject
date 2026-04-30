import { Navbar } from "./Navbar"
import { HeroSection } from "./HeroSection"
import { FeaturesSection } from "./FeaturesSection"
import { FAQSection } from "./FAQSection"
import "../../landing.css"

interface LandingPageProps {
  onStart: () => void
}

export function LandingPage({ onStart }: LandingPageProps) {
  return (
    <main className="landing-page">
      <Navbar onStart={onStart} />
      <HeroSection onStart={onStart} />
      <FeaturesSection />
      <FAQSection />

      <footer className="landing-footer">
        <p>© {new Date().getFullYear()} SuperPicture · AI Thumbnail Generator</p>
      </footer>
    </main>
  )
}
