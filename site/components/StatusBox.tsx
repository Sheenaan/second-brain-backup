import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"

/**
 * StatusBox: a short line under the page title, e.g. "3 open to-dos · 7 decisions · 6 open questions".
 * Each count links to its section further down. The counts come from the StatusCounter transformer
 * (site/plugins/statusCounter.ts), so they are computed at every site build and never maintained by hand.
 * Copied into quartz/components/ by site/build.sh.
 */

type Item = { count: number; anchor?: string; noun: string }

function label(item: Item): string {
  return `${item.count} ${item.noun}${item.count === 1 ? "" : "s"}`
}

const StatusBox: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  const counts = (fileData.statusCounts ?? {}) as Record<string, Item | undefined>
  const items = [counts.todos, counts.decisions, counts.questions].filter(
    (i): i is Item => i !== undefined,
  )
  if (items.length === 0) return null

  return (
    <nav class={classNames(displayClass, "status-box")} aria-label="Status">
      <span class="status-box-label">Status</span>
      <ul>
        {items.map((item) => (
          <li class={item.count === 0 ? "status-zero" : undefined}>
            {item.anchor ? <a href={`#${item.anchor}`}>{label(item)}</a> : label(item)}
          </li>
        ))}
      </ul>
    </nav>
  )
}

StatusBox.css = `
.status-box {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.25rem 0.75rem;
  margin: 1rem 0 0.5rem 0;
  padding: 0.6rem 0.9rem;
  border: 1px solid var(--lightgray);
  border-left: 4px solid var(--secondary);
  border-radius: 6px;
  background-color: var(--highlight);
  font-size: 0.95rem;
  line-height: 1.5;
}
.status-box .status-box-label {
  font-family: var(--headerFont);
  font-weight: 700;
  color: var(--dark);
}
.status-box ul {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0;
  list-style: none;
  margin: 0;
  padding: 0;
}
.status-box li {
  margin: 0;
  color: var(--darkgray);
}
.status-box li:not(:last-child)::after {
  content: "·";
  margin: 0 0.5rem;
  color: var(--gray);
}
.status-box a {
  font-weight: 600;
  color: var(--secondary);
  text-decoration: none;
}
.status-box a:hover {
  color: var(--tertiary);
}
.status-box .status-zero a {
  font-weight: 400;
  color: var(--darkgray);
}
`

export default (() => StatusBox) satisfies QuartzComponentConstructor
