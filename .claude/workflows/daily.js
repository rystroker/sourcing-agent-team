export const meta = {
  name: 'sourcing-daily',
  description: 'Morning run: Call List and Scoreboard in parallel, then contacts and a brief per new builder, then the Strategist writes priorities, Ron list, conversion read and dashboard',
  whenToUse: 'The /daily morning run once README.md marks this script ready. Pass args {date: "YYYY-MM-DD", notes: "..."}.',
  phases: [
    { title: 'Prioritize and score', detail: 'builder-prioritization and scoreboard run side by side' },
    { title: 'Processing', detail: 'builder-prioritization works the check list until checks not run = 0 (D-104)' },
    { title: 'Contacts and briefs', detail: 'one skip-trace then one brief per new builder, no barrier' },
    { title: 'Merge', detail: 'cheap merge of per-builder files into contacts.md and briefs/INDEX.md' },
    { title: 'Strategist', detail: 'priorities, Ron list, conversion read, dashboard' },
  ],
}

// DRAFT: not yet run end to end. Scripts cannot call Date.now(), so the run date comes in via args.
const date = args && args.date
if (!date) throw new Error('pass args {date: "YYYY-MM-DD", notes: "optional notes from Ryan"}')
const notes = (args && args.notes) || ''
const runDir = `runs/${date}`

const CALL_LIST = {
  type: 'object',
  properties: {
    path: { type: 'string' },
    newBuilders: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          builder: { type: 'string' }, siteCode: { type: 'string' }, metro: { type: 'string' },
          rep: { type: 'string' }, hubspotCompanyId: { type: 'string' },
        },
        required: ['builder', 'siteCode', 'metro'],
      },
    },
    flagged: { type: 'array', items: { type: 'string' } },
    counts: { type: 'string' },
  },
  required: ['path', 'newBuilders', 'flagged'],
}
const SHORT = {
  type: 'object',
  properties: { path: { type: 'string' }, summary: { type: 'string' }, flagged: { type: 'array', items: { type: 'string' } } },
  required: ['path', 'summary', 'flagged'],
}

phase('Prioritize and score')
log(`Morning run for ${date}`)
const [callList, scoreboard] = await parallel([
  () => agent(
    `Build today's Call List for ${date} exactly as your agent file says. Step zero: python3 -I lib/jev_decide.py --doctor --date ${date}; if ok is false it is your first Blocked / flagged line. Then the script sequence in your agent file (sheet_json_to_csv, prioritize, match_hubspot with its Jev pass, the Elementix loan screen, build_call_list) and make the typed decisions on candidates only, write ${runDir}/call-list.md and call-list.csv. Notes from the Strategist: ${notes || 'none'}. Return the path, the builders that are NEW to today's list (flag new or call now) with their rep and HubSpot company id if matched, every Blocked / flagged line (the doctor result and any dry-run Decisions count included), and the tier and drop counts as one string.`,
    { agentType: 'builder-prioritization', phase: 'Prioritize and score', label: 'call-list', schema: CALL_LIST }),
  () => agent(
    `Refresh the Scoreboard for ${date} exactly as your agent file says and write ${runDir}/scoreboard.md. Return the path, the headline line as summary, and every Blocked / flagged line.`,
    { agentType: 'scoreboard', phase: 'Prioritize and score', label: 'scoreboard', schema: SHORT }),
])
if (!callList) throw new Error('Call List failed; nothing to prepare')
const builders = callList.newBuilders || []
log(`${builders.length} new builders today; ${(callList.flagged || []).length} flagged`)

phase('Processing')
// D-104 (Ryan, 2026-12-22: "The data refresh is a process. It can't be accountable"): one agent works every check not run.
// The agent runs coverage.py --todo itself; check_run "processing" fails a run whose check list has no report.
const processing = await agent(
  `processing ${date}: run python3 -I scripts/coverage.py --date ${date} --todo, then work ${runDir}/processing-todo.csv and the daily research queue ("Waiting on data" leads in ${runDir}/gates.json, verify_queue.py --area-todo) per your Processing section, and end with coverage.py --report. Return the report path, your SCORE line as summary, and one flagged line per check still not run (lead, check, why, who it waits on).`,
  { agentType: 'builder-prioritization', phase: 'Processing', label: 'processing', schema: SHORT })
if (!processing) log('Processing failed: check_run "processing" will list the unworked check list')

phase('Contacts and briefs')
// Paused Workers are data in rules/workers.json (Ryan, 2026-12-01: "pause sending the Briefs until we've refined the templates").
// While outreach_prep.paused is true this phase must not run; the script is an unrun draft and has no file read, so it stops here.
if (true) throw new Error('Outreach Prep is paused (rules/workers.json): do not run this workflow until the brief step reads the pause')
const prepared = await pipeline(
  builders,
  b => agent(
    `Skip-trace ONE builder as your agent file says: ${b.builder} (site ${b.siteCode}, ${b.metro}${b.hubspotCompanyId ? ', HubSpot company ' + b.hubspotCompanyId : ', not in HubSpot'}). Write ${runDir}/contacts/${b.siteCode}.people.json, run python3 -I scripts/contacts_input.py --date ${date} --people that file, and use its roles and confidences. Write ${runDir}/contacts/${b.siteCode}.md with the Contacts rows, Fixes and For Ron sections for this builder only, ending with the script's Decisions line. Return the path, a one-line summary (best contact and confidence, or "no contact found, tried: ..."), and flags.`,
    { agentType: 'skip-tracing', phase: 'Contacts and briefs', label: `contacts:${b.builder}`, schema: SHORT }),
  (contacts, b) => agent(
    `Write the brief for ONE builder as your agent file says: ${b.builder} (site ${b.siteCode}, ${b.metro}, rep ${b.rep || 'unassigned'}). Contacts are in ${contacts ? contacts.path : 'no contacts file (skip tracing failed)'}; the Call List row is in ${callList.path}. Pick the hook with python3 -I scripts/hooks.py --date ${date} --site ${b.siteCode} (never by reading the row yourself). Write ${runDir}/briefs/${b.siteCode}.md and create the Gmail draft (never send). Return the path, a one-line summary (contact chosen, hook with how it was chosen, draft id), and flags.`,
    { agentType: 'outreach-prep', phase: 'Contacts and briefs', label: `brief:${b.builder}`, schema: SHORT }),
)

phase('Merge')
const merged = await agent(
  `Merge the per-builder files under ${runDir}/contacts/ into ${runDir}/contacts.md and contacts.csv (Contacts table, Fixes table, For Ron list, coverage number at the top) and the files under ${runDir}/briefs/ into ${runDir}/briefs/INDEX.md, in the column orders the skip-tracing and outreach-prep agent files specify. Do not change any row's content. Then run python3 -I scripts/merge_decisions.py --date ${date} and append its printed Jev table to ${runDir}/usage.md (create the file if missing). Return the two paths and the coverage number as summary; put any dry-run count the script reports in flagged.`,
  { phase: 'Merge', label: 'merge', schema: SHORT, model: 'haiku', effort: 'low' })

phase('Strategist')
const results = {
  processing: processing ? { path: processing.path, score: processing.summary, flagged: processing.flagged } : 'processing failed',
  callList: { path: callList.path, counts: callList.counts, flagged: callList.flagged, newBuilders: builders.length },
  scoreboard: scoreboard ? { path: scoreboard.path, headline: scoreboard.summary, flagged: scoreboard.flagged } : 'scoreboard failed',
  prepared: prepared.filter(Boolean).map(p => p.summary),
  merged: merged ? merged.summary : 'merge failed',
}
const strategist = await agent(
  `It is ${date}. The specialists have run; their results: ${JSON.stringify(results)}. Notes from Ryan: ${notes || 'none'}. Do steps 3 to 7 of your "Every morning" section (next touch for every builder, Ron's HubSpot list, conversion read, the daily dashboard with its refutation pass through scripts/refute.py, priorities and Ryan's note) and write them to ${runDir}/. Read ${runDir}/jev-doctor.json first: if ok is false it leads Ryan's note. Return the paths, Ryan's note as summary, and every blocked item from any agent.`,
  { agentType: 'gtm-strategist', phase: 'Strategist', label: 'strategist', schema: SHORT })

log(`Run complete; ${budget.spent()} tokens spent`)
return { date, runDir, callList: callList.path, scoreboard: scoreboard && scoreboard.path, strategist, tokensSpent: budget.spent() }
