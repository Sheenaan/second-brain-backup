import { QuartzTransformerPlugin } from "../types"
import { Root, Element, ElementContent } from "hast"
import { toString } from "hast-util-to-string"
import { headingRank } from "hast-util-heading-rank"

/**
 * StatusCounter: counts, at build time, the open to-dos, decisions and open questions on each page,
 * and records the heading each count links to. The StatusBox component shows the result under the title.
 * Copied into quartz/plugins/transformers/ by site/build.sh. Rules (also in the vault's CLAUDE.md):
 * - open to-dos: every unchecked checkbox on the page; links to the "To do" heading, else to the
 *   level-2 heading above the first open checkbox.
 * - decisions: top-level list items under a heading named "Decisions" (or "Decision log").
 * - open questions: top-level list items under a heading named "Open questions", "Open checks" or
 *   "Open points" (a trailing note in brackets is ignored, e.g. "Open checks (from the spreadsheet)").
 * A section runs until the next heading of the same or a higher level; its sub-headings belong to it.
 */

export interface StatusItem {
  count: number
  anchor?: string
  noun: string
}

export interface StatusCounts {
  todos?: StatusItem
  decisions?: StatusItem
  questions?: StatusItem
}

const TODO_HEADING = /^(to ?-?dos?|tasks)$/i
const DECISION_HEADING = /^decisions?( log)?$/i
const QUESTION_HEADING = /^open (questions?|checks?|points?)$/i

function headingText(node: Element): string {
  return toString(node)
    .replace(/\s*\([^)]*\)\s*$/, "")
    .trim()
}

function isList(node: ElementContent): node is Element {
  return node.type === "element" && (node.tagName === "ul" || node.tagName === "ol")
}

function countOpenCheckboxes(node: ElementContent): number {
  if (node.type !== "element") return 0
  if (node.tagName === "input" && node.properties?.type === "checkbox") {
    return node.properties?.checked ? 0 : 1
  }
  return node.children.reduce((sum, child) => sum + countOpenCheckboxes(child as ElementContent), 0)
}

export const StatusCounter: QuartzTransformerPlugin = () => ({
  name: "StatusCounter",
  htmlPlugins() {
    return [
      () => (tree: Root, file) => {
        let todoCount = 0
        let todoAnchor: string | undefined
        let todoHeadingAnchor: string | undefined
        let decisions: StatusItem | undefined
        let questions: StatusItem | undefined

        let lastH2: string | undefined
        let lastHeading: string | undefined
        // the decisions/questions section we are in, if any
        let section: { kind: "decisions" | "questions"; rank: number } | undefined

        for (const node of tree.children) {
          if (node.type !== "element") continue
          const rank = headingRank(node)
          if (rank) {
            const id = typeof node.properties?.id === "string" ? node.properties.id : undefined
            const text = headingText(node)
            lastHeading = id
            if (rank <= 2) lastH2 = id
            if (section && rank <= section.rank) section = undefined
            if (!todoHeadingAnchor && TODO_HEADING.test(text)) todoHeadingAnchor = id
            if (DECISION_HEADING.test(text)) {
              section = { kind: "decisions", rank }
              decisions ??= { count: 0, anchor: id, noun: "decision" }
            } else if (QUESTION_HEADING.test(text)) {
              section = { kind: "questions", rank }
              const noun = "open " + text.toLowerCase().replace(/^open /, "").replace(/s$/, "")
              questions ??= { count: 0, anchor: id, noun }
            }
            continue
          }

          const open = countOpenCheckboxes(node)
          if (open > 0) {
            todoCount += open
            todoAnchor ??= lastH2 ?? lastHeading
          }

          if (section && isList(node)) {
            const items = node.children.filter(
              (c) => c.type === "element" && c.tagName === "li",
            ).length
            if (section.kind === "decisions" && decisions) decisions.count += items
            if (section.kind === "questions" && questions) questions.count += items
          }
        }

        const counts: StatusCounts = {}
        if (todoCount > 0 || todoHeadingAnchor) {
          counts.todos = {
            count: todoCount,
            anchor: todoHeadingAnchor ?? todoAnchor,
            noun: "open to-do",
          }
        }
        if (decisions) counts.decisions = decisions
        if (questions) counts.questions = questions
        file.data.statusCounts = counts
      },
    ]
  },
})

declare module "vfile" {
  interface DataMap {
    statusCounts: StatusCounts
  }
}
