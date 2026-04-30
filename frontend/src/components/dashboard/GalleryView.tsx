import { useState } from "react"
import { GalleryHorizontal, RefreshCw, X, ArrowRight, Wand2, Clock, Tag, Users, Layers, Download } from "lucide-react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { titleCase } from "./controls"
import { downloadImage } from "./PreviewPanel"

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"

export type HistoryItem = {
  _id: string
  mode: string
  prompt: string
  images: string[]
  metadata?: Record<string, unknown>
  created_at?: string
}

export function imageUrl(path: string) {
  if (path.startsWith("http")) return path
  if (path.startsWith("/")) return `${API_BASE_URL}${path}`
  return `${API_BASE_URL}/thumbnails/${path}`
}

function formatDate(dateStr?: string) {
  if (!dateStr) return null
  try {
    return new Intl.DateTimeFormat("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    }).format(new Date(dateStr))
  } catch {
    return null
  }
}

// ── Detail Modal ──────────────────────────────────────────
interface DetailModalProps {
  item: HistoryItem
  onClose: () => void
  onUse: (item: HistoryItem) => void
}

function DetailModal({ item, onClose, onUse }: DetailModalProps) {
  const [activeImg, setActiveImg] = useState(0)
  const meta = item.metadata ?? {}

  const metaFields: { icon: typeof Tag; label: string; value: string }[] = []
  if (meta.niche)    metaFields.push({ icon: Tag,    label: "Niche",    value: String(meta.niche) })
  if (meta.tone)     metaFields.push({ icon: Layers, label: "Tone",     value: String(meta.tone) })
  if (meta.audience) metaFields.push({ icon: Users,  label: "Audience", value: String(meta.audience) })

  return (
    <>
      {/* Backdrop */}
      <div className="modal-backdrop" onClick={onClose} />

      {/* Panel */}
      <div className="modal-panel" role="dialog" aria-modal="true" aria-label="Thumbnail details">
        {/* Header */}
        <div className="modal-header">
          <div className="modal-mode-badge">{titleCase(item.mode)}</div>
          {formatDate(item.created_at) && (
            <span className="modal-date">
              <Clock size={13} />
              {formatDate(item.created_at)}
            </span>
          )}
          <button className="modal-close" type="button" onClick={onClose} aria-label="Close">
            <X size={18} />
          </button>
        </div>

        {/* Image preview */}
        <div className="modal-preview">
          <img
            src={imageUrl(item.images[activeImg])}
            alt={`Thumbnail variant ${activeImg + 1}`}
            className="modal-main-img"
          />
        </div>

        {/* Variant strip */}
        {item.images.length > 1 && (
          <div className="modal-strip">
            {item.images.map((filename, idx) => (
              <button
                key={filename}
                className={cn("modal-thumb", idx === activeImg && "modal-thumb--active")}
                type="button"
                onClick={() => setActiveImg(idx)}
              >
                <img src={imageUrl(filename)} alt={`Variant ${idx + 1}`} />
                <span>V{idx + 1}</span>
              </button>
            ))}
          </div>
        )}

        {/* Prompt */}
        <div className="modal-section">
          <div className="modal-section-label">
            <Wand2 size={14} />
            Prompt used
          </div>
          <p className="modal-prompt-text">{item.prompt || "—"}</p>
        </div>

        {/* Metadata chips */}
        {metaFields.length > 0 && (
          <div className="modal-section">
            <div className="modal-section-label">
              <Tag size={14} />
              Settings
            </div>
            <div className="modal-meta-chips">
              {metaFields.map(({ icon: Icon, label, value }) => (
                <div className="modal-chip" key={label}>
                  <Icon size={12} />
                  <span className="modal-chip-label">{label}:</span>
                  <span className="modal-chip-value">{titleCase(value)}</span>
                </div>
              ))}
              <div className="modal-chip">
                <Layers size={12} />
                <span className="modal-chip-label">Variants:</span>
                <span className="modal-chip-value">{item.images.length}</span>
              </div>
            </div>
          </div>
        )}

        {/* Action */}
        <div className="modal-actions">
          <Button
            variant="outline"
            onClick={() => void downloadImage(item.images[activeImg], item.images[activeImg])}
          >
            <Download size={15} />
            Download
          </Button>
          <Button variant="outline" onClick={onClose} className="modal-cancel-btn">
            Close
          </Button>
          <Button
            onClick={() => { onUse(item); onClose() }}
            className="modal-use-btn"
          >
            Load into Dashboard
            <ArrowRight size={15} />
          </Button>
        </div>
      </div>
    </>
  )
}

// ── Gallery View ──────────────────────────────────────────
interface GalleryViewProps {
  history: HistoryItem[]
  isLoading: boolean
  onRefresh: () => Promise<void>
  onSelect: (item: HistoryItem) => void
}

export function GalleryView({ history, isLoading, onRefresh, onSelect }: GalleryViewProps) {
  const [selectedItem, setSelectedItem] = useState<HistoryItem | null>(null)

  function openDetail(item: HistoryItem) {
    setSelectedItem(item)
  }

  function closeDetail() {
    setSelectedItem(null)
  }

  return (
    <>
      <section className="gallery-view">
        <div className="gallery-heading">
          <div>
            <h1>Gallery</h1>
            <p>All your saved generations — click any thumbnail to view details</p>
          </div>
          <Button variant="outline" onClick={() => void onRefresh()}>
            <RefreshCw className={cn(isLoading && "animate-spin")} />
            Refresh
          </Button>
        </div>

        {history.length === 0 ? (
          <div className="empty-gallery">
            <GalleryHorizontal />
            <p>{isLoading ? "Loading gallery..." : "No thumbnails yet. Generate your first one!"}</p>
          </div>
        ) : (
          <div className="gallery-grid">
            {history.flatMap((item) =>
              item.images.map((filename, index) => (
                <button
                  className="gallery-card"
                  key={`${item._id}-${filename}`}
                  type="button"
                  onClick={() => openDetail(item)}
                >
                  <div className="gallery-card__img-wrap">
                    <img src={imageUrl(filename)} alt="" />
                    <div className="gallery-card__overlay">
                      <span className="gallery-card__overlay-text">View Details</span>
                    </div>
                  </div>
                  <div className="gallery-card__info">
                    <span className="gallery-card__mode">{titleCase(item.mode)}</span>
                    <small className="gallery-card__variant">Variant {index + 1} of {item.images.length}</small>
                  </div>
                  {item.prompt && (
                    <p className="gallery-card__prompt">{item.prompt.slice(0, 72)}{item.prompt.length > 72 ? "…" : ""}</p>
                  )}
                </button>
              )),
            )}
          </div>
        )}
      </section>

      {selectedItem && (
        <DetailModal
          item={selectedItem}
          onClose={closeDetail}
          onUse={onSelect}
        />
      )}
    </>
  )
}
