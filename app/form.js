// Runs inside the page that is open in Safari. It lists the fields of a form, or fills them in.
// It never sends the form: it presses no Enter key, and it clicks no button except the "Yes" and "No" of a question.
// ponytail: standard fields and lists only. Home-made lists, date pickers and forms inside a frame stay for the person.
(() => {
  const wait = ms => new Promise(done => setTimeout(done, ms))
  const clean = text => (text || "").replace(/\s+/g, " ").trim()
  const norm = text => clean(String(text)).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[*✱]/g, "").trim()
  const bare = text => norm(text).replace(/[^\p{L}\p{N}]/gu, "")  // Some pages write a phone number with spaces.
  const all = root => [...root.querySelectorAll("*")].flatMap(e => e.shadowRoot ? [e, ...all(e.shadowRoot)] : [e])

  // Some forms have a trap: a field that people cannot see. A program that fills it in is refused.
  function seen(e) {
    if (!e) return false
    const box = e.getBoundingClientRect()
    return box.width > 1 && box.height > 1 && box.right + scrollX > 0 && box.bottom + scrollY > 0 &&
      (!e.checkVisibility || e.checkVisibility({checkOpacity: true, checkVisibilityCSS: true}))
  }
  const seenAround = e => [e, e.parentElement, e.parentElement?.parentElement, e.parentElement?.parentElement?.parentElement].some(seen)

  function kind(e) {
    if (e.disabled || e.getAttribute("aria-hidden") === "true") return ""
    if (e.tagName === "SELECT") return seen(e) ? "list" : ""
    if (e.getAttribute("role") === "combobox") return seen(e.parentElement) ? "search list" : ""
    if (e.tagName === "TEXTAREA" || e.contentEditable === "true") return seen(e) ? "long text" : ""
    if (e.tagName !== "INPUT" || ["hidden", "submit", "button", "reset", "image", "password"].includes(e.type)) return ""
    if (["file", "radio", "checkbox"].includes(e.type)) return seenAround(e) ? e.type : ""
    return seen(e) ? "text" : ""
  }

  const byId = (e, ids) => (ids || "").split(" ").map(id => id && e.getRootNode().getElementById?.(id)).filter(Boolean)
  const label = e => clean([...(e.labels || [])].map(l => words(l)).join(" ")) ||
    clean(byId(e, e.getAttribute("aria-labelledby")).map(l => l.innerText).join(" ")) || clean(e.getAttribute("aria-label"))

  function words(box, without = []) {
    const walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT), out = []
    for (let t; (t = walk.nextNode());) {
      const p = t.parentElement
      if (!p.closest("select,textarea,script,style,button,[role=listbox]") && !without.some(w => w.contains(p)) &&
          (!p.checkVisibility || p.checkVisibility())) out.push(t.data)
    }
    return clean(out.join(" "))
  }

  // The question is the text around a field, as far as the next field. It holds the label and the explanation.
  function question(field, inputs) {
    const choose = field.type.startsWith("choose"), own = choose ? field.parts.flatMap(e => [...(e.labels || [])]) : []
    let text = ""
    for (let box = field.parts[0].parentElement; box; box = box.parentElement) {
      if (inputs.some(e => !field.parts.includes(e) && box.contains(e))) break
      const more = words(box, own)
      if (more.length > 700) break
      text = more || text
    }
    const name = choose ? "" : label(field.parts[0])
    return clean((text.includes(name) ? "" : name + " ") + text) || field.parts[0].placeholder || ""
  }

  const yesNo = e => {  // Ashby shows two buttons in front of one hidden box.
    const buttons = [...e.parentElement.querySelectorAll("button[type=button]")]
    return e.type === "checkbox" && buttons.length === 2 && /^(yes|oui|ja|s[ií])$/i.test(clean(buttons[0].innerText)) ? buttons : null
  }

  function fields() {
    const inputs = all(document).filter(kind), groups = new Map()
    for (const e of inputs) {
      const together = ["radio", "checkbox"].includes(e.type) && e.name ? e.type + e.name : e
      groups.set(together, [...(groups.get(together) || []), e])
    }
    return [...groups.values()].map(parts => {
      const e = parts[0], field = {parts, type: kind(e)}
      if (field.type === "radio" || field.type === "checkbox") {
        field.buttons = yesNo(e)
        field.options = field.buttons ? field.buttons.map(b => clean(b.innerText)) : parts.map(p => label(p) || p.value)
        field.type = field.type === "checkbox" && !field.buttons ? "choose any" : "choose one"
      }
      if (field.type === "list") field.options = [...e.options].filter(o => !o.disabled && o.value).map(o => clean(o.text))
      field.question = question(field, inputs)
      if (field.type === "file") field.question = clean(`${field.question} (${e.name || e.id})`)
      field.required = parts.some(p => p.required || p.getAttribute("aria-required") === "true") || /[*✱]/.test(field.question)
      return field
    })
  }

  function value(field) {
    const e = field.parts[0]
    if (field.type === "file") return [...e.files].map(f => f.name).join(", ")
    if (field.buttons) return field.chosen || ""
    if (field.type === "list") return e.value ? clean(e.selectedOptions[0]?.text) : ""
    if (field.type.startsWith("choose")) return field.options.filter((_, i) => field.parts[i].checked).join(", ")
    if (field.type !== "search list") return e.value ?? e.innerText
    const shown = e.parentElement.parentElement.querySelector("[class*=single-value],[class*=singleValue],[class*=multi-value]")
    return clean(shown?.innerText || e.value || (e.tagName === "INPUT" ? "" : e.innerText))
  }

  const tell = (e, type, more) => e.dispatchEvent(new (type.startsWith("key") ? KeyboardEvent : type.startsWith("mouse") || type === "click" ?
    MouseEvent : Event)(type, {bubbles: true, cancelable: true, composed: true, ...more}))
  const press = e => ["mousedown", "mouseup", "click"].forEach(type => tell(e, type, {button: 0}))
  const key = (e, name) => ["keydown", "keyup"].forEach(type => tell(e, type, {key: name, code: name, keyCode: {ArrowDown: 40, Escape: 27}[name]}))

  function type(e, text) {
    e.focus()
    if (e.isContentEditable) return e.innerText = text, tell(e, "input")
    // Pages made with React see a change only when it goes through the browser's own setter.
    Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e), "value").set.call(e, text)
    tell(e, "input")
  }

  function shown(e) {
    const lists = byId(e, e.getAttribute("aria-controls") || e.getAttribute("aria-owns"))
    return (lists.length ? lists : [document]).flatMap(all).filter(o => o.getAttribute("role") === "option" && seen(o))
  }
  async function open(e) {
    e.focus()
    key(e, "ArrowDown")
    for (let i = 0; i < 5 && !shown(e).length; i++) await wait(100)
    return shown(e)
  }
  async function close(e) {
    key(e, "Escape")
    e.blur()
    await wait(50)
  }

  // Claude sees only the start of a long list, so there "France" can also mean "France +33". In a short list, "No" is only "No".
  function position(texts, answer) {
    const exact = texts.findIndex(t => norm(t) === norm(answer))
    const near = exact < 0 && texts.length > 40 ? texts.filter(t => norm(t).startsWith(norm(answer) + " ")) : []
    return near.length === 1 ? texts.indexOf(near[0]) : exact
  }

  async function pick(field, answer) {
    const e = field.parts[0], same = o => norm(o.innerText) === norm(answer)
    const before = await open(e)
    let option = before[position(before.map(o => o.innerText), answer)]
    if (!option && e.tagName === "INPUT") {
      type(e, answer)
      tell(e, "keyup", {key: "Unidentified"})
      for (let i = 0; i < (before.length ? 8 : 25) && !option; i++) {
        await wait(200)
        // A town comes back with its region: "Paris" gives "Paris, France".
        option = shown(e).find(same) || (!before.length && i > 4 && shown(e).find(o => norm(o.innerText).startsWith(norm(answer))))
      }
    }
    const choices = before.map(o => clean(o.innerText))
    const chosen = option && clean(option.innerText)
    if (option) press(option)
    else if (e.tagName === "INPUT") type(e, "")
    await wait(150)
    await close(e)
    if (!option) throw choices.length ? "Not one of the answers: " + few(choices).join(" / ") : "The list does not have this answer."
    return chosen
  }

  function attach(e, file) {
    const bytes = Uint8Array.from(atob(file.data), c => c.charCodeAt(0)), box = new DataTransfer()
    box.items.add(new File([bytes], file.name, {type: file.type}))
    e.files = box.files
    tell(e, "input"), tell(e, "change")
  }

  async function fill(field, answer) {
    const e = field.parts[0]
    if (!e.isConnected) throw "The page changed. Read the form again."
    if (field.type === "search list") return field.wanted = await pick(field, answer)
    if (field.type === "file") return attach(e, answer)
    if (field.options) {
      if (field.type === "list" && typeof answer === "string") answer = field.options[position(field.options, answer)] || answer
      const wanted = (field.options.length === 1 && typeof answer === "boolean" ? (answer ? field.options : []) : [].concat(answer)).map(norm)
      const wrong = wanted.filter(w => !field.options.some(o => norm(o) === w))
      if (wrong.length || (field.type !== "choose any" && wanted.length !== 1)) throw "Not one of the answers: " + few(field.options).join(" / ")
      const on = field.options.map(o => wanted.includes(norm(o)))
      if (field.type === "list") {
        e.selectedIndex = [...e.options].findIndex(o => !o.disabled && o.value && norm(o.text) === wanted[0])
        tell(e, "input"), tell(e, "change")
      } else if (field.buttons) {
        field.buttons[on.indexOf(true)].click()
        field.chosen = field.options[on.indexOf(true)]
      } else field.parts.forEach((p, i) => p.checked !== on[i] && (p.type === "checkbox" || on[i]) && p.click())
      return field.wanted = field.options.filter((_, i) => on[i]).join(", ")
    }
    if (e.maxLength > 0 && String(answer).length > e.maxLength) throw `Too long: ${e.maxLength} characters at most.`
    type(e, String(answer))
    tell(e, "change")
    e.blur()
    field.wanted = String(answer)
  }

  const few = list => list.length > 40 ? [...list.slice(0, 15), `... ${list.length} answers in all`] : list

  async function read() {
    const found = window.shortlistFields = fields()
    for (const field of found) if (field.type === "search list") {
      field.options = (await open(field.parts[0])).map(o => clean(o.innerText))
      await close(field.parts[0])
    }
    const links = [...document.querySelectorAll("iframe")].filter(f => seen(f) && f.offsetHeight > 300 && !/captcha/.test(f.src)).map(f => f.src)
      .concat([...document.querySelectorAll("a[href]")].filter(a => seen(a) && a.innerText.length < 60 && !/linkedin|indeed|xing/i.test(a.innerText) &&
        /^\W*(apply|postule[rz]?|je postule|candidater|jetzt bewerben|solicitar)\b/i.test(clean(a.innerText))).map(a => a.href))
    return {page: location.href, title: document.title, links: [...new Set(links)].filter(u => /^https?:/.test(u) && u.split("#")[0] !== location.href.split("#")[0]),
      fields: found.map((f, i) => ({n: i + 1, question: f.question, type: f.type, required: f.required, value: value(f),
        ...(f.options && {options: f.options.length ? few(f.options) : ["Not shown. Write the answer, and the page searches for it."]})}))}
  }

  async function write(answers) {
    const found = window.shortlistFields
    if (!found) throw "The page changed. Read the form again."
    const stop = event => { event.preventDefault(); event.stopImmediatePropagation() }
    addEventListener("submit", stop, true)
    const problems = {}, chosen = Object.keys(answers).map(n => [n, found[n - 1]])
    // Many websites read an attached CV and fill in fields from it. The answers come after, so they stay.
    chosen.sort(([, a], [, b]) => (b?.type === "file") - (a?.type === "file"))
    let files = 0
    for (const [n, field] of chosen) {
      if (field?.type === "file") files++
      else if (files) files = 0, await wait(5000)
      try {
        if (!field) throw "There is no field with this number."
        await fill(field, answers[n])
      } catch (e) { problems[n] = String(e.message || e) }
      await wait(50)
    }
    await wait(1000)
    removeEventListener("submit", stop, true)
    return {fields: chosen.filter(([, f]) => f).map(([n, f]) => {
      const now = f.type === "file" && document.body.innerText.includes(answers[n].name) ? answers[n].name : value(f)
      const right = f.type === "file" || f.type === "search list" ? now : bare(now) === bare(f.wanted ?? "")
      return {n: +n, question: f.question.slice(0, 80), value: now, ...(problems[n] ? {problem: problems[n]} : !right && {problem: "The page did not keep this answer."})}
    }), empty: found.map((f, i) => ({n: i + 1, question: f.question.slice(0, 80), required: f.required, type: f.type, value: value(f)}))
      .filter(f => !f.value && !(f.n in answers)).map(({value, ...f}) => f), wrong: Object.keys(problems).filter(n => !found[n - 1])}
  }

  window.shortlistForm = task => {
    window.shortlistResult = ""
    ;(task ? write(task) : read()).then(r => r, e => ({error: String(e.message || e)})).then(r => { window.shortlistResult = JSON.stringify(r) })
  }
})()
