import "../../landing.css"

// All 19 real thumbnail images from iloveimg-converted (served from /public/thumbnails/)
const ALL_IMAGES = [
  "OvWVo4NW2sgR72YwSnT01hWFVJ9gsmAoPylL3tXab5KCvuxU.jpg",
  "OvWVo4NW2sgR87oWylCQiT0kOdpRfUnrI4BGsjLatuhHVZbK.jpg",
  "OvWVo4NW2sgR91r9Vvn0dPTgkUR3NqFci5WYpDrLjOyeMoKJ.jpg",
  "OvWVo4NW2sgRDWmfqvJOoG3kXbMJRtfALnSsgmNaluYqwKW4.jpg",
  "OvWVo4NW2sgRE8NnZB9D6dfETQFPLNCzcO5XlnGu4BrJytpo.jpg",
  "OvWVo4NW2sgRFkKbzhBj1PZ8uNOf9gwY7KLctCRAGnX63EMD.jpg",
  "OvWVo4NW2sgRGoC5DIVWO1nc8pMlAYm7LTE4hiCy3GRJoV25.jpg",
  "OvWVo4NW2sgRJ4dPy7iXAjmD08HdtfzPZME4NR5cU7XrqY3k.jpg",
  "OvWVo4NW2sgRN8qdTpRQcDakGJRdl476r8nsWPhqVZ5AjfFz.jpg",
  "OvWVo4NW2sgRNGhEyhRQcDakGJRdl476r8nsWPhqVZ5AjfFz.jpg",
  "OvWVo4NW2sgRPWaalDwQ1qAVw5KByO290HJFPp3ngLE6Uabl.jpg",
  "OvWVo4NW2sgRPy1JjywQ1qAVw5KByO290HJFPp3ngLE6Uabl.jpg",
  "OvWVo4NW2sgRQW4OCVaCDQEydRoHnBPZxOusSJLWKmhk2Vfa.jpg",
  "OvWVo4NW2sgRWMdOumkTDc8d6GqSg19Hn5amurMjyfJRCx3z.jpg",
  "OvWVo4NW2sgRbQZweozQAgNGYnMb0BD7JiPadyW6Of5wFxtc.jpg",
  "OvWVo4NW2sgRc6PW8uIfmeRNEAyzgOI7xj9hZokQ2G0683pb.jpg",
  "OvWVo4NW2sgRfJ4TdAlNMTo2R3zwkCEjveLWhQOSFKJGHb8x.jpg",
  "OvWVo4NW2sgRlWCc5Z2eQv4DO01KVRXtPZFL9SqC5xBTeoMi.jpg",
  "OvWVo4NW2sgRu94zVEPlMQKrCSj9JPbmt0kcOTzq14wXhyLI.jpg",
]

// Split into two rows
const ROW_ONE = ALL_IMAGES.slice(0, 10)
const ROW_TWO = ALL_IMAGES.slice(9)

interface CarouselStripProps {
  images: string[]
  direction?: "left" | "right"
  speed?: number
}

function CarouselStrip({ images, direction = "left", speed = 35 }: CarouselStripProps) {
  // Duplicate for seamless loop
  const doubled = [...images, ...images]

  return (
    <div className="carousel-strip-wrapper" aria-hidden="true">
      <div
        className="carousel-track"
        style={{
          animationName: direction === "left" ? "scrollLeft" : "scrollRight",
          animationDuration: `${speed}s`,
        }}
      >
        {doubled.map((filename, idx) => (
          <div className="carousel-slide" key={`${filename}-${idx}`}>
            <img
              src={`/thumbnails/${filename}`}
              alt=""
              loading="lazy"
              draggable={false}
            />
          </div>
        ))}
      </div>
    </div>
  )
}

export function CarouselSection() {
  return (
    <div className="carousel-section">
      <CarouselStrip images={ROW_ONE} direction="left" speed={40} />
      <CarouselStrip images={ROW_TWO} direction="right" speed={36} />
    </div>
  )
}
