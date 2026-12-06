(function () {
  "use strict";
  var copy = {
    ko: { brand: "킹보드", home: "홈", privacy: "개인정보처리방침", privacyShort: "개인정보", feedback: "건의사항", feedbackShort: "건의", terms: "이용약관", termsShort: "약관", page: "이용약관·크레딧 안내", menu: "주요 메뉴" },
    en: { brand: "Kingboard", home: "Home", privacy: "Privacy Policy", privacyShort: "Privacy", feedback: "Feedback", feedbackShort: "Feedback", terms: "Terms", termsShort: "Terms", page: "Terms & Credit Notice", menu: "Main menu" },
    ja: { brand: "Kingboard", home: "ホーム", privacy: "プライバシーポリシー", privacyShort: "プライバシー", feedback: "ご意見", feedbackShort: "ご意見", terms: "利用規約", termsShort: "規約", page: "利用規約・クレジットのご案内", menu: "メインメニュー" }
  };
  var buttons = document.querySelectorAll("[data-set]");
  function set(language, remember) {
    if (!Object.prototype.hasOwnProperty.call(copy, language)) language = "ko";
    var text = copy[language];
    var prefix = language === "ko" ? "./" : "./" + language + "/";
    var links = { brand: prefix, home: prefix, feedback: prefix + "feedback.html", privacy: "./privacy.html?lang=" + language, terms: "./terms.html?lang=" + language };
    document.documentElement.setAttribute("data-lang", language);
    document.documentElement.lang = language;
    document.title = text.page + " - " + text.brand;
    document.querySelector(".menu").setAttribute("aria-label", text.menu);
    document.querySelectorAll("[data-nav-copy]").forEach(function (node) {
      node.textContent = text[node.getAttribute("data-nav-copy")];
    });
    document.querySelectorAll("[data-site-link]").forEach(function (node) {
      node.setAttribute("href", links[node.getAttribute("data-site-link")]);
    });
    document.querySelectorAll(".t1").forEach(function (node) {
      var visible = node.closest("[data-l]").getAttribute("data-l") === language;
      if (visible) { node.setAttribute("role", "heading"); node.setAttribute("aria-level", "1"); }
    });
    buttons.forEach(function (button) {
      button.setAttribute("aria-pressed", button.getAttribute("data-set") === language ? "true" : "false");
    });
    if (remember) {
      try { localStorage.setItem("kb-lang", language); } catch (_) {}
      var url = new URL(location.href);
      url.searchParams.set("lang", language);
      history.replaceState(null, "", url.href);
    }
  }
  var saved;
  try { saved = localStorage.getItem("kb-lang"); } catch (_) {}
  var requested = new URL(location.href).searchParams.get("lang");
  var browserLanguage = (navigator.language || "ko").slice(0, 2).toLowerCase();
  set(requested || saved || browserLanguage, false);
  buttons.forEach(function (button) {
    button.addEventListener("click", function () { set(button.getAttribute("data-set"), true); });
  });
})();
