import { ArrowRight } from "lucide-react"
import { Button } from "@/components/ui/button"
import { CarouselSection } from "./CarouselSection"
import "../../landing.css"

interface HeroSectionProps {
  onStart: () => void
}

export function HeroSection({ onStart }: HeroSectionProps) {
  return (
    <section className="landing-hero">
      <div className="hero-copy">
        <h1>
          Create viral{" "}
          <span className="hero-youtube-word">
            YouTube
            <svg className="hero-underline-svg" viewBox="0 0 220 12" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <path d="M2 9 C 50 3, 120 3, 218 9" stroke="#d40000" strokeWidth="3" strokeLinecap="round" fill="none"/>
            </svg>
          </span>{" "}
          thumbnails instantly
        </h1>
        <p>No design skills needed. Built to stop scrolling and increase click-through rates.</p>
        <Button className="hero-button" size="lg" onClick={onStart}>
          Go to Dashboard
          <ArrowRight />
        </Button>
      </div>

      <CarouselSection />
    </section>
  )
}
