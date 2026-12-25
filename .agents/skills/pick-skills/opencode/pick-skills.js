// pick-skills for OpenCode 2.x: does what Claude Code does with a long skill list.
//
// OpenCode sends the description of every skill with every model call; with 736 skills that was 303,000
// characters. This plugin sends the names instead, and asks once per session whether to go through all skills.
// After a yes, the pick-skills skill starts one helper agent, and only that helper gets the descriptions.
//
// Install: copy this file to ~/.config/opencode/plugins/pick-skills.js (setup-opencode.ps1 does it).
// Turn off: delete that copy and restart OpenCode.
//
// Only the outgoing request changes: skills, permissions and saved chats stay as they are, and every skill still
// loads by its ID. If a later OpenCode writes its list another way, nothing is replaced and the full list is sent.

const LIST = /<available_skills>\n([\s\S]*?)<\/available_skills>/
const ENTRY = /<skill>\s*<id>([\s\S]*?)<\/id>\s*<name>[\s\S]*?<\/name>\s*<description>([\s\S]*?)<\/description>\s*<\/skill>/g

// The pick-skills skill starts its helper's task with this word.
const HELPER = /^\s*pick-skills:/i
const LONGEST = 300 // characters kept per description for the helper, as in pick_skills.py

// The user's global rules send agents to these, so they keep their description.
const DESCRIBED = new Set(["ai-slop-guard", "lessons-learned", "pick-skills"])

const QUESTION =
  "The user has several hundred skills, and the list above shows most of them by name only, to save tokens. " +
  "They asked to be asked about it at the start of every session. " +
  "So the first time they ask for work in this session, the first step, before other skills and before starting, is one question with the `question` tool: " +
  '"Shall I go through all your skills and pick the ones this work needs?" with the options "Yes, pick them" and "No, just start". ' +
  "After a yes, load the `pick-skills` skill; it says how. After a no, start the work and don't ask again. " +
  "The question isn't needed for a quick question or chat, when the user already named the skills to use or answered this, " +
  "or when a summary of earlier work shows that the session is already under way."

function shorten(text) {
  const line = text.replace(/\s+/g, " ").trim()
  return line.length <= LONGEST ? line : line.slice(0, LONGEST).replace(/ \S*$/, "") + " ..."
}

function startsAsHelper(messages) {
  const first = messages?.find((m) => m.role === "user")
  const parts = typeof first?.content === "string" ? [{ type: "text", text: first.content }] : (first?.content ?? [])
  return parts.some((p) => p.type === "text" && HELPER.test(p.text))
}

function rewrite(event) {
  for (const part of event.system) {
    const list = typeof part.text === "string" ? part.text.match(LIST) : null
    if (!list) continue
    const skills = [...list[1].matchAll(ENTRY)].map(([, id, description]) => ({ id, description }))
    // Not every entry understood: leave the list alone instead of hiding skills.
    if (!skills.length || skills.length !== list[1].split("<skill>").length - 1) return

    let text
    if (startsAsHelper(event.messages)) {
      text = `<available_skills>\n${skills.map((s) => `${s.id}: ${shorten(s.description)}`).join("\n")}\n</available_skills>`
    } else {
      const described = skills.filter((s) => DESCRIBED.has(s.id))
      const named = skills.filter((s) => !DESCRIBED.has(s.id))
      text =
        "<available_skills>\n" +
        described.map((s) => `${s.id}: ${s.description}\n`).join("") +
        "The rest by ID only. Load one with the skill tool when its name fits the task:\n" +
        `${named.map((s) => s.id).join(", ")}\n</available_skills>`
      // Helper agents have no question tool, so they aren't told to ask.
      if (event.tools?.question) text += `\n\n${QUESTION}`
    }
    part.text = part.text.replace(LIST, () => text)
    return
  }
}

export default {
  id: "pick-skills",
  async setup(ctx) {
    await ctx.session.hook("context", rewrite)
  },
  // OpenCode 1.x loads the file too, but has no such hook: nothing changes there.
  async server() {
    return {}
  },
}
