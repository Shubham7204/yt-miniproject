import { Download, Loader2, Wand2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"

export type ThumbnailImage = {
  index: number
  url: string
  filename: string
}

export function imageUrl(path: string) {
  if (path.startsWith("http")) return path
  if (path.startsWith("/")) return `${API_BASE_URL}${path}`
  return `${API_BASE_URL}/thumbnails/${path}`
}

export async function downloadImage(path: string, filename = "thumbnail.jpg") {
  const url = imageUrl(path)
  const response = await fetch(url)
  if (!response.ok) {
    throw new Error("Could not download image")
  }

  const blob = await response.blob()
  const objectUrl = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = objectUrl
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(objectUrl)
}

interface PreviewPanelProps {
  isLoading: boolean
  currentImage: ThumbnailImage | undefined
  currentImages: ThumbnailImage[]
  activeImage: number
  setActiveImage: (i: number) => void
}

export function PreviewPanel({
  isLoading,
  currentImage,
  currentImages,
  activeImage,
  setActiveImage,
}: PreviewPanelProps) {
  return (
    <section className="preview-wrap">
      <div className={cn("preview-stage", currentImage && "has-image")}>
        {isLoading ? (
          <div className="preview-empty">
            <Loader2 className="size-8 animate-spin" />
            <p>Generating thumbnails</p>
          </div>
        ) : currentImage ? (
          <img
            src={imageUrl(currentImage.url)}
            alt={`Generated thumbnail ${activeImage + 1}`}
          />
        ) : (
          <div className="preview-empty">
            <Wand2 className="size-10" />
            <h1>Choose Mode</h1>
            <p>Text, YouTube, image inspiration, or quick edits.</p>
          </div>
        )}

        {currentImage && !isLoading ? (
          <Button
            className="preview-download"
            variant="secondary"
            type="button"
            onClick={() => void downloadImage(currentImage.url, currentImage.filename)}
          >
            <Download />
            Download
          </Button>
        ) : null}
      </div>

      {currentImages.length > 1 && (
        <div className="strip">
          {currentImages.map((image, index) => (
            <button
              key={image.filename}
              className={cn("thumb", index === activeImage && "is-active")}
              type="button"
              onClick={() => setActiveImage(index)}
            >
              <img src={imageUrl(image.url)} alt="" />
            </button>
          ))}
        </div>
      )}
    </section>
  )
}
