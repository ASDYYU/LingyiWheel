// SPDX-License-Identifier: GPL-3.0-only; Copyright (C) 2026 ASDYYU
(function(){
  "use strict";
  var $ = function(id){ return document.getElementById(id); };
  var doc = document, root = doc.documentElement;
  var gate = $("gate"), sheet = $("sheet"), about = $("aboutPage"), world = $("worldPanel");
  var soundBtn = $("soundBtn"), bgmToggle = $("bgmToggle"), motionToggle = $("motionToggle");
  var navItems = Array.prototype.slice.call(doc.querySelectorAll(".miu-nav-item"));
  var sheetTabs = Array.prototype.slice.call(doc.querySelectorAll(".sheet-tabs [data-panel]"));
  var aboutScroll = doc.querySelector(".about-scroll");
  var MOTION_KEY = "lingyi.ui.reduceMotion";

  function setNav(name){
    navItems.forEach(function(btn){
      var key = btn.id === "navGame" ? "game"
        : btn.id === "navHome" ? "home" : "";
      btn.classList.toggle("active", key === name);
    });
  }
  function refreshNav(){
    setNav(about && about.classList.contains("open") ? "home" : "game");
  }
  function setSheetTab(panel){
    sheetTabs.forEach(function(tab){
      tab.classList.toggle("active", tab.getAttribute("data-panel") === panel);
    });
  }
  function hideGate(){ if(gate) gate.classList.add("hide"); }
  function openWorld(){ if(world) world.classList.add("open"); }
  function closeWorld(){ if(world) world.classList.remove("open"); }
  function openAbout(){
    if(!about) return;
    about.classList.add("open");
    about.setAttribute("aria-hidden", "false");
    if(aboutScroll) aboutScroll.scrollTop = 0;
    refreshNav();
  }
  function closeAbout(){
    if(!about) return;
    about.classList.remove("open");
    about.setAttribute("aria-hidden", "true");
    refreshNav();
  }
  function closeSheet(){
    if(sheet) sheet.classList.remove("open");
  }

  var toastEl = $("toast"), toastTimer = null;
  function toast(msg){
    if(!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ toastEl.classList.remove("show"); }, 1900);
  }

  // Cover: continue text, start, game shortcuts.
  var saved = null;
  try { saved = JSON.parse(localStorage.getItem("lingyi.wheel.v2") || "null"); } catch(e) {}
  if(gate){
    var gateStart = $("gateStart");
    if(gateStart){
      if(saved && saved.r) gateStart.textContent = "继续这一局";
      gateStart.onclick = function(){
        hideGate();
        refreshNav();
        var audio = $("bgm");
        if(audio && (!saved || saved.aud !== false)){
          audio.volume = .45;
          var pr = audio.play();
          if(pr && pr.catch) pr.catch(function(){});
        }
      };
    }
    var gateCodex = $("gateCodex");
    if(gateCodex) gateCodex.onclick = function(){
      hideGate();
      var b = doc.querySelector('.sheet-tabs [data-panel="codex"]');
      if(b) b.click();
    };
    var gateWorld = $("gateWorld");
    if(gateWorld) gateWorld.onclick = openWorld;
  }

  if(world){
    world.addEventListener("click", function(ev){ if(ev.target === world) closeWorld(); });
  }
  var worldClose = $("worldClose");
  if(worldClose) worldClose.onclick = closeWorld;
  var worldBtn = $("worldBtn");
  if(worldBtn) worldBtn.onclick = openWorld;
  var gameWorldBtn = $("gameWorldBtn");
  if(gameWorldBtn) gameWorldBtn.onclick = openWorld;
  var aboutCluster = $("aboutCluster");
  if(aboutCluster) aboutCluster.onclick = openWorld;

  // Bottom navigation.
  var navGame = $("navGame");
  if(navGame) navGame.onclick = function(){
    closeSheet();
    closeAbout();
    refreshNav();
  };
  var navHome = $("navHome");
  if(navHome) navHome.onclick = function(){
    closeSheet();
    openAbout();
  };
  var aboutBack = $("aboutBack");
  if(aboutBack) aboutBack.onclick = closeAbout;

  // Keep the Miuix active states in sync with the game's own panel handler.
  doc.addEventListener("click", function(ev){
    var btn = ev.target && ev.target.closest ? ev.target.closest("[data-panel]") : null;
    if(!btn) return;
    var panel = btn.getAttribute("data-panel");
    setSheetTab(panel);
  });
  if(sheet){
    var wasOpen = sheet.classList.contains("open");
    if(window.MutationObserver){
      new MutationObserver(function(){
        var isOpen = sheet.classList.contains("open");
        if(isOpen === wasOpen) return;
        wasOpen = isOpen;
        if(!isOpen){
          refreshNav();
          setSheetTab(null);
        }
      }).observe(sheet, { attributes: true, attributeFilter: ["class"] });
    }
  }
  var sheetClose = $("sheetClose");
  if(sheetClose) sheetClose.addEventListener("click", function(){
    setTimeout(function(){ if(sheet && !sheet.classList.contains("open")) refreshNav(); }, 0);
  });
  refreshNav();

  // Background music switch: drive the original sound button so game state stays authoritative.
  function readAud(){
    try {
      var raw = localStorage.getItem("lingyi.wheel.v2");
      if(raw){
        var state = JSON.parse(raw);
        if(state && typeof state.aud === "boolean") return state.aud;
      }
    } catch(e) {}
    if(soundBtn) return /开/.test(soundBtn.textContent || "");
    return true;
  }
  function syncBgm(){
    if(!bgmToggle) return;
    bgmToggle.setAttribute("aria-checked", readAud() ? "true" : "false");
  }
  if(bgmToggle) bgmToggle.addEventListener("click", function(){
    if(soundBtn && typeof soundBtn.onclick === "function"){
      soundBtn.click();
    } else {
      try {
        var raw = localStorage.getItem("lingyi.wheel.v2");
        var state = raw ? JSON.parse(raw) : { c: {}, h: [], a: [], r: null, aud: true };
        state.aud = !(state && typeof state.aud === "boolean" ? state.aud : true);
        localStorage.setItem("lingyi.wheel.v2", JSON.stringify(state));
      } catch(e) {}
    }
    window.setTimeout(syncBgm, 0);
  });
  if(soundBtn && window.MutationObserver){
    new MutationObserver(syncBgm).observe(soundBtn, { childList: true, characterData: true, subtree: true });
  }
  syncBgm();

  // Reduced motion preference.
  function readMotion(){
    try { return localStorage.getItem(MOTION_KEY) === "1"; } catch(e) { return false; }
  }
  function applyMotion(on){
    root.classList.toggle("ly-reduce", !!on);
    if(motionToggle) motionToggle.setAttribute("aria-checked", on ? "true" : "false");
  }
  if(motionToggle) motionToggle.addEventListener("click", function(){
    var on = !readMotion();
    try { localStorage.setItem(MOTION_KEY, on ? "1" : "0"); } catch(e) {}
    applyMotion(on);
  });
  applyMotion(readMotion());

  // Reset lives on the About page; after the second confirmation, return to the wheel.
  var resetBtn = $("resetBtn");
  if(resetBtn) resetBtn.addEventListener("click", function(){
    window.setTimeout(function(){
      if(typeof resetBtn.onclick === "function" && resetBtn.textContent.trim() === "重置") closeAbout();
    }, 0);
  });

  // Copy the final reading.
  var copyBtn = $("copyBtn");
  if(copyBtn) copyBtn.onclick = function(){
    var name = (($("fName") || {}).textContent || "").trim();
    var score = (($("fScore") || {}).textContent || "").trim();
    var tag = (($("fTag") || {}).textContent || "").trim();
    var rows = Array.prototype.slice.call(document.querySelectorAll("#fRows .row")).map(function(row){
      var k = row.querySelector(".k"), v = row.querySelector(".v");
      return k && v ? k.textContent.trim() + "：" + v.textContent.trim() : "";
    }).filter(Boolean);
    var text = "【灵异复苏·转盘人生】\n" + name + "\n" + tag + "\n" + score + "\n" + rows.join("\n");
    function fallbackCopy(value){
      try {
        var ta = document.createElement("textarea");
        ta.value = value;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed"; ta.style.left = "-9999px"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.focus(); ta.select();
        var ok = document.execCommand("copy");
        ta.remove();
        return ok;
      } catch(e){ return false; }
    }
    function done(ok){ toast(ok ? "命格已复制" : "复制失败，可以长按文字复制"); }
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){ done(true); }, function(){ done(fallbackCopy(text)); });
    } else {
      done(fallbackCopy(text));
    }
  };
})();
