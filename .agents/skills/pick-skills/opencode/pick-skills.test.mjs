// Checks for pick-skills.js. Run: node --test .agents/skills/pick-skills/opencode/pick-skills.test.mjs
import assert from "node:assert/strict"
import { test } from "node:test"
import plugin from "./pick-skills.js"

let rewrite
await plugin.setup({ session: { hook: async (name, callback) => { assert.equal(name, "context"); rewrite = callback } } })

const entry = (id, description) =>
  `  <skill>\n    <id>${id}</id>\n    <name>${id}</name>\n    <description>${description}</description>\n  </skill>\n`
const LONG = "Use when a form is tested. " + "word ".repeat(100)
const guidance = "Before.\n<available_skills>\n" + entry("form-cro", LONG) + entry("pick-skills", "Costs $& and $1.\nTwo lines.") +
  entry("seo", "Search.") + "</available_skills>\n\nInstructions from: AGENTS.md"

function run({ text = guidance, tools = { question: {} }, prompt = "build a page" } = {}) {
  const event = { system: [{ type: "text", text: "Base." }, { type: "text", text }], tools, messages: [{ role: "user", content: [{ type: "text", text: prompt }] }] }
  rewrite(event)
  assert.equal(event.system[0].text, "Base.")
  return event.system[1].text
}

test("main chat: names only, a few descriptions kept, one question, the rest untouched", () => {
  const text = run()
  assert.ok(text.startsWith("Before.\n<available_skills>\n") && text.endsWith("\n\nInstructions from: AGENTS.md"))
  assert.ok(text.includes("form-cro, seo\n") && !text.includes("Use when a form") && !text.includes("Search."))
  assert.ok(text.includes("pick-skills: Costs $& and $1.\nTwo lines."))
  assert.equal(text.split("Shall I go through all your skills").length, 2)
})

test("the same request gives the same text, so the provider's cache keeps working", () => {
  assert.equal(run(), run())
})

test("agents without the question tool aren't told to ask", () => {
  assert.ok(!run({ tools: {} }).includes("Shall I go through"))
})

test("the helper gets every description, shortened, and no question", () => {
  const text = run({ prompt: "pick-skills: choose for a landing page" })
  assert.match(text, /^form-cro: Use when a form is tested\. .{200,280} \.\.\.$/m)
  assert.ok(text.includes("seo: Search.") && text.includes("Two lines.") && !text.includes("Shall I go through"))
})

test("a list in another format, or none, is left as it is", () => {
  for (const text of ["No skills here.", guidance.replace("<id>seo</id>", ""), "<available_skills>\n- seo\n</available_skills>"])
    assert.equal(run({ text }), text)
})
