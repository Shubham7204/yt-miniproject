import { UserRound, ImagePlus, CheckCircle2 } from "lucide-react"
import type { ReactNode } from "react"
import { Label } from "@/components/ui/label"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Switch } from "@/components/ui/switch"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

export const niches = [
  "tech", "finance", "travel", "fitness", "gaming",
  "cooking", "education", "entertainment", "business", "lifestyle",
]
export const tones = ["clickbait", "serious", "funny", "educational", "motivational", "shocking"]

export type FormState = {
  idea: string
  topic: string
  niche: string
  tone: string
  audience: string
  thumbnailText: string
  includeFace: boolean
  includeText: boolean
  youtubeUrl: string
  editInstruction: string
  variationStrength: string
  numImages: string
  referenceFile: File | null
  faceFile: File | null
  editFaceFile: File | null
  editRefFile: File | null
}

export const defaultForm: FormState = {
  idea: "A creator discovering a hidden AI workflow that saves 10 hours a week",
  topic: "AI productivity",
  niche: "tech",
  tone: "clickbait",
  audience: "creators and founders",
  thumbnailText: "AI SECRET",
  includeFace: true,
  includeText: true,
  youtubeUrl: "",
  editInstruction: "make the text bigger and add stronger contrast",
  variationStrength: "medium",
  numImages: "4",
  referenceFile: null,
  faceFile: null,
  editFaceFile: null,
  editRefFile: null,
}

export function titleCase(value: string) {
  return value.replace(/_/g, " ").replace(/\b\w/g, (char) => char.toUpperCase())
}

export function FieldBlock({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="field-block">
      <Label>{label}</Label>
      {children}
    </div>
  )
}

export function OptionSelect({
  options,
  value,
  onChange,
}: {
  options: string[]
  value: string
  onChange: (value: string) => void
}) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger className="w-full bg-white">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option} value={option}>
            {titleCase(option)}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

function FaceUpload({
  form,
  updateForm,
  helperText = "Use this face in the generated thumbnail",
}: {
  form: FormState
  updateForm: <K extends keyof FormState>(key: K, value: FormState[K]) => void
  helperText?: string
}) {
  return (
    <FieldBlock label="Face photo (optional)">
      <div className="upload-box">
        <label className="upload-label" htmlFor="face-file">
          {form.faceFile
            ? <CheckCircle2 className="upload-lucide-icon upload-lucide-icon--done" />
            : <UserRound className="upload-lucide-icon" />}
          <span className="upload-title">
            {form.faceFile ? "Face photo selected" : "Upload face photo"}
          </span>
          <span className="upload-sub">
            {form.faceFile ? form.faceFile.name : helperText}
          </span>
        </label>
        <input
          id="face-file"
          type="file"
          accept="image/png,image/jpeg,image/webp"
          className="upload-input-hidden"
          onChange={(e) => updateForm("faceFile", e.target.files?.[0] ?? null)}
        />
      </div>
    </FieldBlock>
  )
}

export function TextControls({
  form,
  updateForm,
}: {
  form: FormState
  updateForm: <K extends keyof FormState>(key: K, value: FormState[K]) => void
}) {
  return (
    <div className="form-grid">
      <FieldBlock label="Idea">
        <Textarea
          value={form.idea}
          onChange={(e) => updateForm("idea", e.target.value)}
          placeholder="Describe the thumbnail you want"
        />
      </FieldBlock>
      <FieldBlock label="Topic">
        <Input
          value={form.topic}
          onChange={(e) => updateForm("topic", e.target.value)}
          placeholder="Video topic"
        />
      </FieldBlock>
      <FieldBlock label="Niche">
        <OptionSelect options={niches} value={form.niche} onChange={(v) => updateForm("niche", v)} />
      </FieldBlock>
      <FieldBlock label="Tone">
        <OptionSelect options={tones} value={form.tone} onChange={(v) => updateForm("tone", v)} />
      </FieldBlock>
      <FieldBlock label="Audience">
        <Input
          value={form.audience}
          onChange={(e) => updateForm("audience", e.target.value)}
          placeholder="Target viewers"
        />
      </FieldBlock>
      <FieldBlock label="Thumbnail text">
        <Input
          value={form.thumbnailText}
          onChange={(e) => updateForm("thumbnailText", e.target.value)}
          placeholder="Short overlay text"
          disabled={!form.includeText}
        />
      </FieldBlock>
      <div className="toggle-row">
        <span>Face</span>
        <Switch checked={form.includeFace} onCheckedChange={(v) => updateForm("includeFace", v)} />
      </div>
      <div className="toggle-row">
        <span>Text</span>
        <Switch checked={form.includeText} onCheckedChange={(v) => updateForm("includeText", v)} />
      </div>
      <FaceUpload form={form} updateForm={updateForm} />
    </div>
  )
}

export function YoutubeControls({
  form,
  updateForm,
}: {
  form: FormState
  updateForm: <K extends keyof FormState>(key: K, value: FormState[K]) => void
}) {
  return (
    <div className="form-grid">
      <FieldBlock label="YouTube URL">
        <Input
          value={form.youtubeUrl}
          onChange={(e) => updateForm("youtubeUrl", e.target.value)}
          placeholder="https://youtube.com/@creator"
        />
      </FieldBlock>
      <FieldBlock label="Idea">
        <Textarea
          value={form.idea}
          onChange={(e) => updateForm("idea", e.target.value)}
          placeholder="What should the new thumbnail be about?"
        />
      </FieldBlock>
      <FieldBlock label="Niche">
        <OptionSelect options={niches} value={form.niche} onChange={(v) => updateForm("niche", v)} />
      </FieldBlock>
      <FieldBlock label="Tone">
        <OptionSelect options={tones} value={form.tone} onChange={(v) => updateForm("tone", v)} />
      </FieldBlock>
      <FaceUpload form={form} updateForm={updateForm} helperText="Use this face with the creator-inspired style" />
    </div>
  )
}

export function ImageControls({
  form,
  updateForm,
}: {
  form: FormState
  updateForm: <K extends keyof FormState>(key: K, value: FormState[K]) => void
}) {
  return (
    <div className="form-grid">
      <FieldBlock label="Reference image">
        <Input
          type="file"
          accept="image/png,image/jpeg,image/webp"
          onChange={(e) => updateForm("referenceFile", e.target.files?.[0] ?? null)}
        />
      </FieldBlock>
      <FieldBlock label="Idea">
        <Textarea
          value={form.idea}
          onChange={(e) => updateForm("idea", e.target.value)}
          placeholder="Describe the new original thumbnail"
        />
      </FieldBlock>
      <FaceUpload form={form} updateForm={updateForm} helperText="Use this face with the reference style" />
    </div>
  )
}

export function EditControls({
  hasPrompt,
  form,
  updateForm,
}: {
  hasPrompt: boolean
  form: FormState
  updateForm: <K extends keyof FormState>(key: K, value: FormState[K]) => void
}) {
  return (
    <div className="form-grid">
      {/* Text instruction — full width */}
      <FieldBlock label="Edit instruction">
        <Textarea
          value={form.editInstruction}
          onChange={(e) => updateForm("editInstruction", e.target.value)}
          placeholder="e.g. make background darker, increase text size, change shirt color to red..."
        />
      </FieldBlock>

      {/* Face image upload */}
      <FieldBlock label="Replace face (optional)">
        <div className="upload-box">
          <label className="upload-label" htmlFor="edit-face-file">
            {form.editFaceFile
              ? <CheckCircle2 className="upload-lucide-icon upload-lucide-icon--done" />
              : <UserRound className="upload-lucide-icon" />}
            <span className="upload-title">
              {form.editFaceFile ? "Face photo selected" : "Upload face photo"}
            </span>
            <span className="upload-sub">
              {form.editFaceFile ? form.editFaceFile.name : "Replaces the face in the thumbnail"}
            </span>
          </label>
          <input
            id="edit-face-file"
            type="file"
            accept="image/png,image/jpeg,image/webp"
            className="upload-input-hidden"
            onChange={(e) => updateForm("editFaceFile", e.target.files?.[0] ?? null)}
          />
        </div>
      </FieldBlock>

      {/* Reference image upload */}
      <FieldBlock label="Reference image (optional)">
        <div className="upload-box">
          <label className="upload-label" htmlFor="edit-ref-file">
            {form.editRefFile
              ? <CheckCircle2 className="upload-lucide-icon upload-lucide-icon--done" />
              : <ImagePlus className="upload-lucide-icon" />}
            <span className="upload-title">
              {form.editRefFile ? "Reference image selected" : "Upload reference image"}
            </span>
            <span className="upload-sub">
              {form.editRefFile ? form.editRefFile.name : "Style or background reference"}
            </span>
          </label>
          <input
            id="edit-ref-file"
            type="file"
            accept="image/png,image/jpeg,image/webp"
            className="upload-input-hidden"
            onChange={(e) => updateForm("editRefFile", e.target.files?.[0] ?? null)}
          />
        </div>
      </FieldBlock>

      <p className="hint">
        {hasPrompt
          ? "Describe your change above. Optionally upload images to swap the face or set a style reference."
          : "Upload a reference thumbnail first, or generate/select one from the gallery, then describe the edit."}
      </p>
    </div>
  )
}
