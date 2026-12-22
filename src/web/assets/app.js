const main = document.querySelector("#main");
const path = location.pathname;

const resources = {
  "/ui/board": {
    api: "/board", title: "게시판", record: "글",
    fields: [["title", "제목"], ["content", "내용"]],
  },
  "/ui/items": {
    api: "/item", title: "상품", record: "상품",
    fields: [["name", "상품명"], ["price", "가격"], ["rate", "비율"]],
  },
};

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function statusLine(className = "status") {
  const status = element("p", className);
  status.setAttribute("role", "status");
  return status;
}

function showStatus(status, message = "", isError = false) {
  status.textContent = message;
  status.classList.toggle("error", isError);
}

function button(label, variant = "outline") {
  const control = element("button", `button button-${variant}`, label);
  control.type = "button";
  return control;
}

async function request(url, {method = "GET", data} = {}) {
  const headers = new Headers();
  if (data !== undefined) headers.set("Content-Type", "application/json");
  let response;
  try {
    response = await fetch(url, {
      method, headers, body: data === undefined ? undefined : JSON.stringify(data),
    });
  } catch {
    throw new Error("서버에 연결할 수 없습니다. 연결을 확인하고 다시 시도해 주세요.");
  }

  const result = await response.json().catch(() => null);
  if (response.ok) return result;
  throw new Error(typeof result?.detail === "string"
    ? result.detail
    : response.status === 422 ? "입력값을 확인해 주세요." : "요청을 처리하지 못했습니다.");
}

function featureHeading(title, action) {
  const heading = element("div", "feature-heading");
  heading.append(element("h1", "", title));
  if (action) heading.append(action);
  main.append(heading);
}

function renderChat() {
  featureHeading("AI 채팅");
  const panel = element("section", "panel chat-panel");
  const messages = element("div", "messages");
  messages.setAttribute("role", "log");
  messages.setAttribute("aria-label", "대화");
  const form = element("form", "composer");
  const question = element("textarea");
  question.placeholder = "질문을 입력하세요";
  question.setAttribute("aria-label", "질문");
  question.maxLength = 4000;
  question.required = true;
  question.rows = 2;
  const send = button("전송", "primary");
  send.type = "submit";
  const status = statusLine();
  form.append(question, send);
  panel.append(messages, form, status);
  main.append(panel);

  function message(kind, title, content) {
    const bubble = element("div", `message message-${kind}`);
    bubble.append(element("strong", "", title), element("p", "", content));
    messages.append(bubble);
    messages.scrollTop = messages.scrollHeight;
    return bubble;
  }

  send.disabled = true;
  question.disabled = true;
  showStatus(status, "대화를 불러오는 중…");
  request("/aichat/history").then((history) => {
    for (const turn of history) {
      if (turn.question) message("user", "나", turn.question);
      if (turn.answer) message("assistant", "AI", turn.answer);
    }
    showStatus(status);
  }).catch((error) => showStatus(status, error.message, true)).finally(() => {
    send.disabled = false;
    question.disabled = false;
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const prompt = question.value.trim();
    if (!prompt || send.disabled) return;
    const pending = message("user", "나", prompt);
    send.disabled = true;
    question.disabled = true;
    showStatus(status, "답변을 기다리는 중…");
    try {
      const answer = await request("/aichat/", {method: "POST", data: {question: prompt}});
      message("assistant", "AI", answer);
      question.value = "";
      showStatus(status);
    } catch (error) {
      pending.remove();
      showStatus(status, `${error.message} 전송을 눌러 다시 시도할 수 있습니다.`, true);
    } finally {
      send.disabled = false;
      question.disabled = false;
      if (question.isConnected) question.focus();
    }
  });
}

function renderResource(config) {
  const create = button(`${config.record} 등록`, "primary");
  featureHeading(config.title, create);
  const list = element("section", "panel record-list");
  list.setAttribute("aria-label", `${config.title} 목록`);
  const status = statusLine();
  const editor = element("dialog");
  const detail = element("dialog");
  main.append(status, list, editor, detail);

  function dialogContents(dialog, title) {
    dialog.replaceChildren();
    const heading = element("div", "dialog-heading");
    const close = element("button", "close", "×");
    close.type = "button";
    close.setAttribute("aria-label", "닫기");
    close.addEventListener("click", () => dialog.close());
    heading.append(element("h2", "", title), close);
    dialog.append(heading);
    dialog.setAttribute("aria-label", title);
  }

  async function loadList(notice = "") {
    showStatus(status, "목록을 불러오는 중…");
    try {
      const records = await request(`${config.api}/getall`);
      list.replaceChildren();
      if (!records.length) list.append(element("p", "empty", `등록된 ${config.record}이 없습니다.`));
      for (const row of records) {
        const item = element("button", "record-row");
        item.type = "button";
        item.append(element("strong", "", row[config.fields[0][0]]), element("span", "arrow", "→"));
        item.addEventListener("click", () => showDetail(row.id));
        list.append(item);
      }
      showStatus(status, notice);
    } catch (error) {
      showStatus(status, error.message, true);
      const retry = button("목록 다시 불러오기");
      retry.addEventListener("click", () => loadList());
      list.replaceChildren(retry);
    }
  }

  async function showDetail(id) {
    dialogContents(detail, `${config.record} 상세`);
    const body = element("div", "detail-body");
    const notice = statusLine();
    detail.append(body, notice);
    if (!detail.open) detail.showModal();
    showStatus(notice, "불러오는 중…");
    try {
      const encoded = encodeURIComponent(id);
      const row = await request(`${config.api}/get/${encoded}`);
      if (!body.isConnected) return;
      const data = element("dl", "record-data");
      for (const [name, label] of config.fields) {
        data.append(element("dt", "", label), element("dd", "", row[name]));
      }
      const actions = element("div", "dialog-actions");
      const edit = button("수정", "primary");
      const remove = button("삭제", "danger");
      edit.addEventListener("click", () => {
        detail.close();
        openEditor(row);
      });
      remove.addEventListener("click", async () => {
        if (!window.confirm(`이 ${config.record}을 삭제할까요?`)) return;
        remove.disabled = true;
        edit.disabled = true;
        showStatus(notice, "삭제 중…");
        try {
          await request(`${config.api}/delete/${encoded}`, {method: "DELETE"});
          detail.close();
          await loadList("삭제했습니다.");
        } catch (error) {
          showStatus(notice, error.message, true);
          remove.disabled = false;
          edit.disabled = false;
        }
      });
      actions.append(remove, edit);
      body.append(data, actions);
      showStatus(notice);
    } catch (error) {
      showStatus(notice, error.message, true);
    }
  }

  function openEditor(row) {
    dialogContents(editor, `${config.record} ${row ? "수정" : "등록"}`);
    const form = element("form");
    for (const [name, label] of config.fields) {
      const field = element("label", "", label);
      const input = element(name === "content" ? "textarea" : "input");
      if (name === "content") input.rows = 5;
      if (name === "price" || name === "rate") {
        input.type = "number";
        input.min = name === "price" ? "1" : "0";
        input.step = name === "price" ? "1" : "any";
        if (name === "price") input.max = "2147483647";
      }
      input.required = true;
      input.name = name;
      input.value = row?.[name] ?? "";
      field.append(input);
      form.append(field);
    }
    const submit = button("저장", "primary");
    submit.type = "submit";
    const notice = statusLine();
    form.append(notice, submit);
    editor.append(form);
    editor.showModal();
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (submit.disabled) return;
      const data = Object.fromEntries(new FormData(form));
      for (const [name] of config.fields) {
        data[name] = name === "price" || name === "rate" ? Number(data[name]) : data[name].trim();
      }
      if (Object.values(data).some((value) => typeof value === "number" ? value <= 0 || !Number.isFinite(value) : !value)) {
        showStatus(notice, "모든 내용을 입력하고 숫자는 0보다 크게 입력해 주세요.", true);
        return;
      }
      submit.disabled = true;
      showStatus(notice, "저장 중…");
      const endpoint = row ? `modify/${encodeURIComponent(row.id)}` : "create";
      try {
        await request(`${config.api}/${endpoint}`, {method: row ? "PUT" : "POST", data});
        editor.close();
        await loadList("저장했습니다.");
      } catch (error) {
        showStatus(notice, error.message, true);
      } finally {
        submit.disabled = false;
      }
    });
  }

  create.addEventListener("click", () => openEditor());
  loadList();
}

function render() {
  for (const link of document.querySelectorAll("nav a")) {
    if (link.getAttribute("href") === path) link.setAttribute("aria-current", "page");
  }
  main.replaceChildren();
  if (path === "/") {
    main.append(document.querySelector("#home-template").content.cloneNode(true));
  } else if (path === "/ui/chat") {
    document.title = "AI 채팅 · AI Chat";
    renderChat();
  } else {
    const config = resources[path];
    document.title = `${config.title} · AI Chat`;
    renderResource(config);
  }
}

render();
