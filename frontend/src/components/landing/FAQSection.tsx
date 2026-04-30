import { useState } from "react"
import { ChevronDown } from "lucide-react"
import "../../landing.css"

const FAQ_ITEMS = [
  {
    question: "What is SuperPicture?",
    answer:
      "SuperPicture is an AI-powered YouTube thumbnail generator. You describe your video idea, choose a style and tone, and our AI creates professional, scroll-stopping thumbnail variations — no Photoshop or design skills required.",
  },
  {
    question: "Do I need any design skills to use it?",
    answer:
      "None at all. SuperPicture is built specifically for creators who want high-quality thumbnails without learning design tools. Just type what you want in plain English and the AI handles everything.",
  },
  {
    question: "How many thumbnails can I generate at once?",
    answer:
      "You can generate 1 to 4 thumbnail variations per request. This lets you A/B test different compositions, colors, and text placements to find the one that gets the most clicks.",
  },
  {
    question: "What generation modes are available?",
    answer:
      "There are four modes: Text to Thumbnail (describe your idea), YouTube Inspiration (paste a channel URL for style reference), Image Inspiration (upload a reference image), and Edit with Words (refine an existing thumbnail using simple instructions).",
  },
  {
    question: "Can I edit a thumbnail after it's generated?",
    answer:
      "Yes. Use the Edit with Words mode to fine-tune any generated thumbnail. Want a darker background, bigger text, or a different color scheme? Just describe the change and the AI applies it instantly.",
  },
  {
    question: "Where are my generated thumbnails saved?",
    answer:
      "All thumbnails are saved to your backend history automatically. You can browse, revisit, and re-use any previously generated thumbnail from the Gallery view inside the Dashboard.",
  },
  {
    question: "Can I use a reference thumbnail for inspiration?",
    answer:
      "Absolutely. In Inspiration Mode, you can either paste a YouTube channel URL and the AI will analyze that creator's thumbnail style, or upload your own reference image. Either way, the AI captures the style while generating something original for you.",
  },
]

export function FAQSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(null)

  function toggle(index: number) {
    setOpenIndex((prev) => (prev === index ? null : index))
  }

  return (
    <section className="faq-section" id="faq">
      <div className="faq-heading">
        <h2>Frequently Asked Questions</h2>
        <p>Everything you need to know about SuperPicture</p>
      </div>

      <div className="faq-list" role="list">
        {FAQ_ITEMS.map((item, index) => {
          const isOpen = openIndex === index
          return (
            <div
              key={index}
              className={`faq-item ${isOpen ? "faq-item--open" : ""}`}
              role="listitem"
            >
              <button
                className="faq-question"
                type="button"
                onClick={() => toggle(index)}
                aria-expanded={isOpen}
                id={`faq-q-${index}`}
                aria-controls={`faq-a-${index}`}
              >
                <span>{item.question}</span>
                <ChevronDown className="faq-chevron" />
              </button>
              <div
                className="faq-answer"
                id={`faq-a-${index}`}
                role="region"
                aria-labelledby={`faq-q-${index}`}
              >
                <p>{item.answer}</p>
              </div>
            </div>
          )
        })}
      </div>
    </section>
  )
}
