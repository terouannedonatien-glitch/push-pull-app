/* Moteur de rendu autonome : interprète le gabarit du dashboard ({{chemin}}, <sc-if>, <sc-for>)
   avec Preact, à la place du moteur interne de Claude. */
(function () {
  var h = preact.h;
  var ONLY = /^\{\{\s*([^{}]+?)\s*\}\}$/;
  var ANY = /\{\{\s*([^{}]+?)\s*\}\}/g;

  function lookup(path, scope) {
    path = path.trim();
    if (path === "true") return true;
    if (path === "false") return false;
    var parts = path.split(".");
    var v = scope[parts[0]];
    for (var i = 1; i < parts.length; i++) {
      if (v == null) return undefined;
      v = v[parts[i]];
    }
    return v;
  }

  function str(v) { return v == null || v === false ? "" : String(v); }

  function evalAttr(raw, scope) {
    var m = ONLY.exec(raw);
    if (m) return lookup(m[1], scope);
    if (raw.indexOf("{{") < 0) return raw;
    return raw.replace(ANY, function (_, p) { return str(lookup(p, scope)); });
  }

  function propName(el, name) {
    if (name.slice(0, 2) === "on") {
      var ev = name.slice(2);
      if (ev === "change") {
        var tag = el.tagName.toLowerCase(), type = (el.getAttribute("type") || "").toLowerCase();
        if (tag === "input" && type !== "checkbox" && type !== "radio") return "onInput";
      }
      return "on" + ev;
    }
    return name;
  }

  function compile(node) {
    if (node.nodeType === 3) {
      var t = node.nodeValue;
      if (t.indexOf("{{") < 0) return function () { return t; };
      return function (scope) { return t.replace(ANY, function (_, p) { return str(lookup(p, scope)); }); };
    }
    if (node.nodeType !== 1) return null;
    var tag = node.localName;
    var kids = [];
    for (var c = node.firstChild; c; c = c.nextSibling) { var k = compile(c); if (k) kids.push(k); }
    var renderKids = function (scope) {
      var out = [];
      for (var i = 0; i < kids.length; i++) { var r = kids[i](scope); if (Array.isArray(r)) out.push.apply(out, r); else if (r != null) out.push(r); }
      return out;
    };
    if (tag === "sc-if") {
      var cond = node.getAttribute("value");
      return function (scope) { return evalAttr(cond, scope) ? renderKids(scope) : null; };
    }
    if (tag === "sc-for") {
      var list = node.getAttribute("list"), as = node.getAttribute("as") || "item";
      return function (scope) {
        var arr = evalAttr(list, scope) || [];
        var out = [];
        for (var i = 0; i < arr.length; i++) {
          var s = Object.create(scope); s[as] = arr[i];
          out.push.apply(out, renderKids(s));
        }
        return out;
      };
    }
    var attrs = [];
    for (var a = 0; a < node.attributes.length; a++) {
      var at = node.attributes[a];
      if (at.name.indexOf("hint-") === 0) continue;
      attrs.push([propName(node, at.name), at.value]);
    }
    return function (scope) {
      var props = {};
      for (var i = 0; i < attrs.length; i++) {
        var v = evalAttr(attrs[i][1], scope);
        var n = attrs[i][0];
        if (n === "checked" || n === "disabled") v = v === true || v === "true" || v === "";
        props[n] = v;
      }
      return h(tag, props, renderKids(scope));
    };
  }

  var template = null;

  window.DCLogic = class extends preact.Component {
    render() { return h(preact.Fragment, null, template(this.renderVals())); }
  };

  window.mountDC = function (Component) {
    var src = document.getElementById("dc-template").textContent;
    var doc = new DOMParser().parseFromString("<body>" + src + "</body>", "text/html");
    var roots = [];
    for (var c = doc.body.firstChild; c; c = c.nextSibling) { var k = compile(c); if (k) roots.push(k); }
    template = function (scope) {
      var out = [];
      roots.forEach(function (r) { var x = r(scope); if (Array.isArray(x)) out.push.apply(out, x); else if (x != null) out.push(x); });
      return out;
    };
    preact.render(h(Component, {}), document.getElementById("root"));
  };
})();
