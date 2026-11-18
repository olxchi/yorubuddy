import type { Source } from "../types"

// Every Source must have a label. Add a new Source to types.ts and
// TypeScript will flag this object until you give it one.
const SOURCE_LABEL: Record<Source, string> = {
  dictionary: "Dictionary",
  ai: "AI-generated",
}

type Props = {
  source: Source
}

// The small coloured label saying where a meaning or translation came from (FR7).
export function SourceBadge({ source }: Props) {
  return (
    <span className={`badge badge-${source}`} lang="en">
      {SOURCE_LABEL[source]}
    </span>
  )
}
