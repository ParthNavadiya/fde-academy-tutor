"use strict";

const reviewDays = [1, 3, 7, 14, 30];
const resumeSection = "1/5.9.1";
const foundationModules = {
  1: "FDE fundamentals and complexity",
  2: "Machine learning and product metrics",
  3: "LLMs and prompting",
  4: "RAG, embeddings, tools and agents",
  5: "Python fundamentals",
};
const pythonUnits = [
  "Setup", "Variables and types", "Strings and conversions", "Collections",
  "Conditions and loops", "Functions and lambda", "OOP and SOLID", "Exception handling",
  "Modules, packages and architecture", "File handling and JSON", "Type hints and Pydantic",
  "Async programming", "Decorators and generators", "API integration",
  "Unit testing with pytest", "Final Python project",
];

function readDaily(source) {
  let current;
  const days = [];
  for (const line of source.trim().split(/\r?\n/)) {
    const heading = /^@(\d{2}) (.+)$/.exec(line);
    if (heading) {
      current = { day: Number(heading[1]), title: heading[2], fields: {} };
      days.push(current);
      continue;
    }
    const match = /^([A-Z]):(.+)$/.exec(line);
    if (!match || !current) throw new Error("Unexpected course line: " + line);
    (current.fields[match[1]] ??= []).push(match[2]);
  }
  return days;
}

function readSections(source) {
  return source.trim().split(/\r?\n/).map((line) => {
    const fields = line.split("|");
    if (fields.length !== 9) throw new Error("Unexpected section format: " + fields[0]);
    const [number, title, explanation, example, question, answer, interview, interviewAnswer, task] = fields;
    if (fields.some((field) => !field.trim())) throw new Error("Blank section field: " + number);
    return { number, title, concepts: [explanation], example, check: [question, answer],
      interview: [interview, interviewAnswer], tasks: [task] };
  });
}

function buildCourse(daily, foundations, extension, additions = "", details = {}) {
  const extraByDay = new Map(readSections(extension).map((section) => [Number(section.number), section]));
  const allFoundations = [...readSections(foundations), ...(additions.trim() ? readSections(additions) : [])]
    .sort((a,b) => a.number.localeCompare(b.number, undefined, {numeric:true}));
  const ids = new Set();
  for (const section of allFoundations) {
    if (ids.has(section.number)) throw new Error("Duplicate foundation number " + section.number);
    ids.add(section.number);
    const extra = details["1/" + section.number];
    if (extra) {
      const {conceptsAppend, ...rest} = extra;
      Object.assign(section, rest);
      if (conceptsAppend) section.concepts.push(...conceptsAppend);
    }
    const [module, unit] = section.number.split(".").map(Number);
    section.status = module === 4 && unit === 10 ? "assessment pending" :
      module === 5 && unit > 8 ? "upcoming" : "lesson delivered / review";
  }
  const days = readDaily(daily);
  return days.map((entry) => {
    const { day, fields: f } = entry;
    if (day === 1) {
      const modules = Object.entries(foundationModules).map(([number, title]) => {
        const sections = allFoundations.filter((section) => section.number.split(".")[0] === number);
        return { number, title, sections: sections.map((section) => ({
          ...section, id: day + "/" + section.number,
          unit: number === "5" ? pythonUnits[Number(section.number.split(".")[1]) - 1] : null,
        })) };
      });
      return { day, title: "Foundations and Python masterclass", topic: "Foundations",
        deliverable: "One labeled service ticket, a Python exception lab, and a short recall of the FDE fundamentals.",
        verification: "Explain the difference between syntax, runtime and logical errors. Run the exception lab, review its outcomes, and show one Python test.",
        modules };
    }

    const extra = extraByDay.get(day);
    if (!extra) throw new Error("Missing deep dive for day " + day);
    const overview = {
      number: "1.1", id: day + "/1.1", title: entry.title, concepts: f.C,
      example: f.E[0], flow: f.F[0], bridge: f.B[0],
      check: f.Q[0].split(" || "), interview: f.I[0].split(" || "),
      tasks: ["Explain the example in your own words and name the decision the engineer owns."],
    };
    const practice = {
      number: "2.1", id: day + "/2.1", title: "Hands-on lab and solution", concepts: [f.B[0]],
      example: f.E[0], check: f.Q[1].split(" || "), interview: f.I[1].split(" || "),
      tasks: f.L, solution: f.S[0], code: f.K?.join("\n"), verification: f.V[0],
    };
    return { day, title: entry.title, topic: f.M[0], deliverable: f.D[0], verification: f.V[0],
      modules: [
        { number: "1", title: "Concepts and worked example", sections: [overview,
          { ...extra, number: "1.2", id: day + "/1.2" }] },
        { number: "2", title: "Applied practice", sections: [practice] },
      ] };
  });
}

function shiftDate(date, offset) {
  const [year, month, day] = date.split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, day + offset)).toISOString().slice(0, 10);
}

function isDate(value) {
  return typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value) &&
    !Number.isNaN(Date.parse(value)) && shiftDate(value, 0) === value;
}

function dateToday(now = new Date()) {
  const parts = new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Kolkata",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(now);
  const find = name => parts.find(p=>p.type===name).value;
  return [find("year"),find("month"),find("day")].join("-");
}

function blankState() {
  return { version: 1, cursor: resumeSection, availability: 0, approvedDate: null, completed: {}, reviews: {}, notes: {}, quizAttempts:{}, practicalWork:{}, theme:"system" };
}

function completeSection(state, id, today) {
  if (state.completed[id]) return state;
  return { ...state, completed: { ...state.completed, [id]: today },
    reviews: { ...state.reviews, [id]: { stage: 0, due: shiftDate(today, 1) } } };
}

function gradeReview(state, id, correct, today) {
  const card = state.reviews[id];
  if (!card || !card.due || card.due > today) return state;
  const stage = card.stage + Number(correct);
  const tomorrow = shiftDate(today, 1);
  const target = stage < reviewDays.length ? shiftDate(state.completed[id], reviewDays[stage]) : null;
  const due = target === null ? null : correct && target > tomorrow ? target : tomorrow;
  return { ...state, reviews: { ...state.reviews, [id]: { stage, due } } };
}

function validateState(input, sectionIds) {
  const object = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
  const validId = (id) => sectionIds.has(id);
  if (!object(input) || input.version !== 1 || !validId(input.cursor) ||
      ![0, 2, 4, 8].includes(input.availability) ||
      ![input.completed, input.reviews, input.notes].every(object)) {
    throw new Error("Choose an FDE Academy progress backup.");
  }
  for (const [id, date] of Object.entries(input.completed)) {
    if (!validId(id) || !isDate(date) || !Object.hasOwn(input.reviews, id)) {
      throw new Error("The backup has an invalid completion record.");
    }
  }
  for (const [id, review] of Object.entries(input.reviews)) {
    if (!Object.hasOwn(input.completed, id) || !object(review) || !Number.isInteger(review.stage) ||
        review.stage < 0 || review.stage > reviewDays.length ||
        (review.stage === reviewDays.length ? review.due !== null : !isDate(review.due))) {
      throw new Error("The backup has an invalid review record.");
    }
  }
  for (const [id, value] of Object.entries(input.notes)) {
    if (!validId(id) || typeof value !== "string" || value.length > 2000) {
      throw new Error("The backup has an invalid study note.");
    }
  }
  const quizAttempts = input.quizAttempts ?? {};
  const practicalWork = input.practicalWork ?? {};
  if (!object(quizAttempts) || !object(practicalWork) || (input.approvedDate != null && !isDate(input.approvedDate)) ||
      !["system","light","dark"].includes(input.theme ?? "system")) throw new Error("Invalid tutor state.");
  for (const [id, attempts] of Object.entries(quizAttempts)) {
    if (!/^[a-z]+$/.test(id) || !Array.isArray(attempts) || attempts.length > 200 ||
      attempts.some(a => !object(a) || !isDate(a.date) || !Number.isInteger(a.score) || !Number.isInteger(a.total) || a.total < 1 || a.score < 0 || a.score > a.total))
      throw new Error("Invalid quiz history.");
  }
  for (const [key, work] of Object.entries(practicalWork)) {
    if (!/^\d+$/.test(key) || !object(work) || typeof work.text !== "string" || work.text.length>20000 ||
      !Array.isArray(work.checked) || work.checked.some(n=>!Number.isInteger(n)||n<0||n>4))
      throw new Error("Invalid practical record.");
  }
  return {...input,approvedDate:input.approvedDate ?? null, quizAttempts, practicalWork, theme:input.theme ?? "system"};
}

if (typeof module !== "undefined") {
  module.exports = { buildCourse, dateToday, shiftDate, blankState, completeSection, gradeReview, validateState };
}
