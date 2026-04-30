import "../../landing.css"

const features = [
  {
    badge: "Feature 1",
    title: "Text to Thumbnail",
    description:
      "Simply describe what you want, and our AI transforms your words into stunning, professional thumbnails. No design skills needed — just type your idea and watch it come to life in seconds.",
    image: "/thumbnails/OvWVo4NW2sgRGoC5DIVWO1nc8pMlAYm7LTE4hiCy3GRJoV25.jpg",
    imagePosition: "right",
  },
  {
    badge: "Feature 2",
    title: "Inspiration Mode",
    description:
      "Upload any thumbnail you love, and our AI will analyze its style, composition, and visual elements to create something uniquely yours. Get inspired by the best while staying original.",
    image: "/thumbnails/OvWVo4NW2sgRFkKbzhBj1PZ8uNOf9gwY7KLctCRAGnX63EMD.jpg",
    imagePosition: "left",
  },
  {
    badge: "Feature 3",
    title: "Regenerate",
    description:
      "Not quite right? Hit regenerate to create variations of your thumbnail. Each generation brings fresh ideas while maintaining your core concept. Find the perfect version every time.",
    image: "/thumbnails/OvWVo4NW2sgRWMdOumkTDc8d6GqSg19Hn5amurMjyfJRCx3z.jpg",
    imagePosition: "right",
  },
  {
    badge: "Feature 4",
    title: "Edit with Words",
    description:
      "Fine-tune your thumbnails using simple text commands. Want to change the background? Add more contrast? Make the text bigger? Just describe the change and watch it happen instantly.",
    image: "/thumbnails/OvWVo4NW2sgRPy1JjywQ1qAVw5KByO290HJFPp3ngLE6Uabl.jpg",
    imagePosition: "left",
  },
]

export function FeaturesSection() {
  return (
    <section className="features-section" id="features">
      <div className="features-heading">
        <h2>Features in action</h2>
        <p>Every feature is designed to help you create scroll-stopping YouTube thumbnails in minutes</p>
      </div>

      <div className="features-list">
        {features.map((feature) => (
          <div
            key={feature.badge}
            className={`feature-card ${feature.imagePosition === "left" ? "feature-card--img-left" : ""}`}
          >
            {feature.imagePosition === "right" ? (
              <>
                <div className="feature-card__text">
                  <span className="feature-badge">{feature.badge}</span>
                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </div>
                <div className="feature-card__img">
                  <img src={feature.image} alt={feature.title} loading="lazy" />
                </div>
              </>
            ) : (
              <>
                <div className="feature-card__img">
                  <img src={feature.image} alt={feature.title} loading="lazy" />
                </div>
                <div className="feature-card__text">
                  <span className="feature-badge">{feature.badge}</span>
                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </div>
              </>
            )}
          </div>
        ))}
      </div>
    </section>
  )
}
