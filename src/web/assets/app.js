const main = document.querySelector("#main");
const path = location.pathname;
const params = new URLSearchParams(location.search);
const won = new Intl.NumberFormat("ko-KR", {style: "currency", currency: "KRW"});
const categories = ["상의", "하의", "아우터", "니트"];

const sampleProducts = [
  {
    id: "demo-trench", name: "코튼 트렌치코트", category: "아우터", price: 139000,
    image_url: "https://images.unsplash.com/photo-1544997867-784de8a9918e?auto=format&fit=crop&w=800&q=80",
    description: "여유 있는 실루엣과 허리 벨트가 있는 트렌치코트입니다.",
    options: [["베이지", "S", true], ["베이지", "M", false], ["베이지", "L", true], ["블랙", "M", true]],
  },
  {
    id: "demo-tee", name: "베이직 코튼 티셔츠", category: "상의", price: 29000,
    image_url: "https://images.unsplash.com/photo-1722310752951-4d459d28c678?auto=format&fit=crop&w=800&q=80",
    description: "목선이 단정한 라운드넥 티셔츠입니다. 단독으로 입거나 셔츠 안에 겹쳐 입기 좋습니다.",
    options: [["화이트", "S", true], ["화이트", "M", true], ["화이트", "L", false], ["블랙", "M", true]],
  },
  {
    id: "demo-denim", name: "스트레이트 데님", category: "하의", price: 69000,
    image_url: "https://images.unsplash.com/photo-1664095885291-80e42e5692ae?auto=format&fit=crop&w=800&q=80",
    description: "허리부터 밑단까지 곧게 떨어지는 스트레이트 핏 데님입니다.",
    options: [["인디고", "26", true], ["인디고", "28", true], ["인디고", "30", false]],
  },
  {
    id: "demo-knit", name: "소프트 라운드 니트", category: "니트", price: 59000,
    image_url: "https://images.unsplash.com/photo-1760013531865-89ff324f83a6?auto=format&fit=crop&w=800&q=80",
    description: "차분한 색감의 라운드넥 니트입니다. 소매와 밑단에 골지 짜임을 더했습니다.",
    options: [["크림", "S", true], ["크림", "M", true], ["올리브", "M", false], ["올리브", "L", true]],
  },
].map(({options, ...product}) => ({
  ...product,
  variants: options.map(([color, size, in_stock]) => ({color, size, in_stock})),
}));

const resources = {
  "/ui/board": {
    api: "/board", title: "게시판", record: "글",
    fields: [["title", "제목"], ["content", "내용"]],
  },
  "/ui/items": {
    api: "/item", title: "기존 상품 관리", record: "상품",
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

async function request(url, {method = "GET", data, signal} = {}) {
  const headers = new Headers();
  if (data !== undefined) headers.set("Content-Type", "application/json");
  let response;
  try {
    response = await fetch(url, {
      method, headers, signal, body: data === undefined ? undefined : JSON.stringify(data),
    });
  } catch {
    throw new Error("서버에 연결할 수 없습니다. 연결을 확인하고 다시 시도해 주세요.");
  }

  const result = await response.json().catch(() => null);
  if (response.ok) return result;
  const error = new Error(typeof result?.detail === "string"
    ? result.detail
    : response.status === 422 ? "입력값을 확인해 주세요." : "요청을 처리하지 못했습니다.");
  error.status = response.status;
  throw error;
}

function itemLink(category, productId) {
  const query = new URLSearchParams();
  if (category) query.set("category", category);
  if (productId) query.set("product", productId);
  return query.size ? `/ui/items?${query}` : "/ui/items";
}

function catalogRequest(url) {
  return request(url, {signal: AbortSignal.timeout(8000)});
}

function productImage(product, eager = false) {
  const frame = element("div", "product-image");
  const fallback = element("span", "image-fallback", "이미지 준비 중");
  frame.append(fallback);
  if (product.image_url) {
    try {
      const source = new URL(product.image_url, location.origin);
      if (source.protocol === "https:" || source.origin === location.origin) {
        const image = element("img");
        image.alt = product.name;
        image.loading = eager ? "eager" : "lazy";
        image.decoding = "async";
        image.addEventListener("error", () => image.remove(), {once: true});
        image.src = source.href;
        frame.append(image);
      }
    } catch {
      // Invalid image addresses leave the placeholder visible.
    }
  }
  return frame;
}

function productCard(product, category) {
  const card = element("a", "product-card");
  card.href = itemLink(category, product.id);
  card.append(
    productImage(product),
    element("p", "product-category", product.category),
    element("h3", "", product.name),
    element("p", "product-price", won.format(product.price)),
  );
  return card;
}

function catalogFeedback(container, message, retry) {
  const status = statusLine("status catalog-message");
  showStatus(status, message);
  container.replaceChildren(status);
  if (retry) {
    const control = button("다시 연결");
    control.addEventListener("click", retry);
    container.append(control);
  }
}

function renderStoreHome() {
  main.append(document.querySelector("#home-template").content.cloneNode(true));
  const heroImage = main.querySelector(".hero-photo img");
  heroImage.addEventListener("error", () => heroImage.remove(), {once: true});
  const grid = main.querySelector(".product-grid");
  const feedback = main.querySelector(".catalog-status");
  async function load() {
    catalogFeedback(feedback, "상품을 불러오는 중…");
    try {
      const products = await catalogRequest("/item/catalog?limit=4");
      grid.replaceChildren(...products.map((product) => productCard(product)));
      catalogFeedback(feedback, products.length ? "" : "곧 새로운 상품이 추가됩니다.");
    } catch {
      grid.replaceChildren(...sampleProducts.map((product) => productCard(product)));
      catalogFeedback(feedback, "상품 서버에 연결할 수 없어 예시 상품을 표시합니다.", load);
    }
  }
  load();
}

function renderCatalog() {
  document.title = "전체 상품 | 결 스튜디오";
  let category = params.get("category") || "";
  const section = element("section", "catalog-page");
  const heading = element("h1", "", "전체 상품");
  const toolbar = element("div", "catalog-toolbar");
  const filters = element("div", "category-filters");
  filters.setAttribute("aria-label", "상품 분류");
  const sorting = element("label", "catalog-sort", "정렬");
  const select = element("select");
  for (const [value, text] of [["newest", "최신순"], ["price_asc", "낮은 가격순"], ["price_desc", "높은 가격순"]]) {
    const option = element("option", "", text);
    option.value = value;
    select.append(option);
  }
  sorting.append(select);
  toolbar.append(filters, sorting);
  const feedback = element("div", "catalog-status");
  const grid = element("div", "product-grid");
  const more = button("상품 더 보기");
  more.classList.add("load-more");
  more.hidden = true;
  section.append(heading, toolbar, feedback, grid, more);
  main.append(section);

  const availableCategories = new Set(categories);
  if (category) availableCategories.add(category);
  const pageSize = 12;
  let offset = 0;
  let generation = 0;

  function addFilter(value) {
    const filter = button(value || "전체");
    filter.dataset.category = value;
    filter.classList.add("category-filter");
    filter.setAttribute("aria-pressed", String(value === category));
    filter.addEventListener("click", () => {
      if (category === value) return;
      category = value;
      history.replaceState(null, "", itemLink(category));
      for (const control of filters.children) {
        control.setAttribute("aria-pressed", String(control.dataset.category === category));
      }
      updateNavigation();
      load();
    });
    filters.append(filter);
  }
  addFilter("");
  availableCategories.forEach(addFilter);

  async function load(append = false) {
    const current = ++generation;
    if (!append) {
      offset = 0;
      grid.replaceChildren();
    }
    more.hidden = true;
    catalogFeedback(feedback, "상품을 불러오는 중…");
    const sort = select.value;
    const query = new URLSearchParams({sort, offset, limit: pageSize});
    if (category) query.set("category", category);
    try {
      const rows = await catalogRequest(`/item/catalog?${query}`);
      if (current !== generation) return;
      for (const product of rows) {
        if (!availableCategories.has(product.category)) {
          availableCategories.add(product.category);
          addFilter(product.category);
        }
        grid.append(productCard(product, category));
      }
      offset += rows.length;
      more.hidden = rows.length < pageSize;
      catalogFeedback(feedback, offset ? "" : "이 분류에 표시할 상품이 없습니다.");
    } catch {
      if (current !== generation) return;
      if (append) {
        catalogFeedback(feedback, "추가 상품을 불러오지 못했습니다.", () => load(true));
        return;
      }
      const samples = sampleProducts.filter((product) => !category || product.category === category);
      if (sort !== "newest") {
        const direction = sort === "price_asc" ? 1 : -1;
        samples.sort((first, second) => direction * (first.price - second.price));
      }
      grid.replaceChildren(...samples.map((product) => productCard(product, category)));
      catalogFeedback(
        feedback,
        samples.length ? "상품 서버에 연결할 수 없어 예시 상품을 표시합니다." : "상품 서버에 연결할 수 없으며 이 분류의 예시 상품도 없습니다.",
        () => load(),
      );
    }
  }
  select.addEventListener("change", () => load());
  more.addEventListener("click", () => load(true));
  load();
}

function variantField(label, name, values) {
  const field = element("fieldset", "variant-field");
  field.append(element("legend", "", label));
  const group = element("div", "variant-options");
  field.append(group);
  for (const {value, outOfStock} of values) {
    const choice = element("label", "variant-option");
    const radio = element("input");
    radio.type = "radio";
    radio.name = name;
    radio.value = value;
    choice.append(radio, element("span", "", outOfStock ? `${value} · 품절` : value));
    group.append(choice);
  }
  return field;
}

function showVariants(container, variants) {
  if (!variants.length) {
    container.append(element("p", "status", "등록된 색상과 사이즈가 없습니다."));
    return;
  }
  const colors = [...new Set(variants.map((variant) => variant.color))];
  const colorField = variantField("색상", "color", colors.map((value) => ({value})));
  const sizeContainer = element("div");
  const status = statusLine("variant-status");
  container.append(colorField, sizeContainer, status);

  function chooseColor(color) {
    const sizes = variants.filter((variant) => variant.color === color);
    const sizeField = variantField("사이즈", "size", sizes.map(({size, in_stock}) => ({
      value: size, outOfStock: !in_stock,
    })));
    sizeField.addEventListener("change", (event) => {
      const selected = sizes.find((variant) => variant.size === event.target.value);
      showStatus(status, selected.in_stock ? "선택한 옵션은 재고가 있습니다." : "선택한 옵션은 품절입니다.", !selected.in_stock);
    });
    sizeContainer.replaceChildren(sizeField);
    showStatus(status, "사이즈를 선택하세요.");
  }
  colorField.addEventListener("change", (event) => chooseColor(event.target.value));
  colorField.querySelector("input").checked = true;
  chooseColor(colors[0]);
}

function renderProduct(id) {
  const container = element("section", "product-detail");
  const back = element("a", "text-link back-link", "← 상품 목록");
  back.href = itemLink(params.get("category"));
  const feedback = element("div", "catalog-status");
  const detail = element("div", "product-detail-layout");
  container.append(back, feedback, detail);
  main.append(container);

  async function load() {
    catalogFeedback(feedback, "상품을 불러오는 중…");
    const sample = sampleProducts.find((product) => product.id === id);
    try {
      const product = sample || await catalogRequest(`/item/catalog/${encodeURIComponent(id)}`);
      document.title = `${product.name} | 결 스튜디오`;
      const information = element("div", "product-information");
      information.append(
        element("p", "product-category", product.category),
        element("h1", "", product.name),
        element("p", "product-price", won.format(product.price)),
      );
      if (product.description) information.append(element("p", "product-description", product.description));
      showVariants(information, product.variants);
      detail.replaceChildren(productImage(product, true), information);
      catalogFeedback(feedback, sample ? "색상과 사이즈를 확인할 수 있는 예시 상품입니다." : "");
    } catch (error) {
      const missing = error.status === 404 || error.status === 422;
      catalogFeedback(
        feedback,
        missing ? "현재 볼 수 없는 상품입니다." : "상품 정보를 불러오지 못했습니다.",
        missing ? undefined : load,
      );
    }
  }
  load();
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

function updateNavigation() {
  const currentCategory = new URLSearchParams(location.search).get("category");
  for (const link of document.querySelectorAll(".site-header nav a")) {
    const target = new URL(link.href);
    const current = target.pathname === path && target.searchParams.get("category") === currentCategory;
    if (current) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
}

function render() {
  updateNavigation();
  main.replaceChildren();
  if (path === "/") {
    renderStoreHome();
  } else if (path === "/ui/chat") {
    document.title = "AI 채팅 | 결 스튜디오";
    renderChat();
  } else if (path === "/ui/items" && params.get("view") !== "legacy") {
    const product = params.get("product");
    if (product) renderProduct(product);
    else renderCatalog();
  } else {
    const config = resources[path];
    document.title = `${config.title} | 결 스튜디오`;
    renderResource(config);
  }
}

render();
