/* ==========================================================================
   VMD Interactive UI Controller (Zero-jQuery Vanilla ES6+)
   Handles: Navbar scroll, Mobile Drawer, Hero Switcher, Regional Pricing Tabs,
   Work Filter, Accessible Accordions, Pointer Spotlight & Modal API Submit.
   ========================================================================== */
(function () {
  "use strict";

  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(pointer: fine)").matches;

  function initNavbarScroll() {
    const navbar = document.querySelector("[data-vmd-navbar]");
    if (!navbar) return;
    const onScroll = () => {
      navbar.classList.toggle("is-scrolled", window.scrollY > 18);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  function initMobileDrawer() {
    const openBtn = document.querySelector("[data-vmd-drawer-open]");
    const closeBtn = document.querySelector("[data-vmd-drawer-close]");
    const drawer = document.querySelector("[data-vmd-drawer]");
    const backdrop = document.querySelector("[data-vmd-drawer-backdrop]");
    if (!openBtn || !drawer || !backdrop) return;

    function toggleDrawer(open) {
      drawer.classList.toggle("is-open", open);
      backdrop.classList.toggle("is-open", open);
      drawer.setAttribute("aria-hidden", open ? "false" : "true");
      openBtn.setAttribute("aria-expanded", open ? "true" : "false");
      document.body.style.overflow = open ? "hidden" : "";
      if (open && closeBtn) {
        closeBtn.focus();
      } else if (!open) {
        openBtn.focus();
      }
    }

    openBtn.addEventListener("click", () => toggleDrawer(true));
    if (closeBtn) closeBtn.addEventListener("click", () => toggleDrawer(false));
    backdrop.addEventListener("click", () => toggleDrawer(false));
    drawer.querySelectorAll("a[href]").forEach((link) => {
      link.addEventListener("click", () => toggleDrawer(false));
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && drawer.classList.contains("is-open")) {
        toggleDrawer(false);
      }
    });
  }

  function initScrollReveal() {
    const nodes = document.querySelectorAll(".vmd-reveal, .vmd-reveal-left, .vmd-reveal-right, .vmd-reveal-scale");
    if (!nodes.length) return;
    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      nodes.forEach((n) => n.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1, rootMargin: "0px 0px -30px 0px" }
    );
    nodes.forEach((el) => observer.observe(el));
  }

  function initHeroConsoleTabs() {
    const tabs = document.querySelectorAll("[data-console-tab]");
    const panes = document.querySelectorAll("[data-console-pane]");
    if (!tabs.length || !panes.length) return;

    tabs.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-console-tab");
        tabs.forEach((b) => {
          const active = b === btn;
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-selected", active ? "true" : "false");
        });
        panes.forEach((pane) => {
          const match = pane.getAttribute("data-console-pane") === target;
          pane.hidden = !match;
        });
      });
    });
  }

  function initPricingTabs() {
    const groups = document.querySelectorAll("[data-pricing-switcher]");
    groups.forEach((group) => {
      const buttons = group.querySelectorAll("[data-pricing-tab]");
      const panels = group.querySelectorAll("[data-pricing-panel]");
      if (!buttons.length || !panels.length) return;

      const activate = (iso) => {
        buttons.forEach((b) => {
          const isMatch = b.getAttribute("data-pricing-tab") === iso;
          b.classList.toggle("is-active", isMatch);
          b.setAttribute("aria-selected", isMatch ? "true" : "false");
        });
        panels.forEach((panel) => {
          const isMatch = panel.getAttribute("data-pricing-panel") === iso;
          panel.hidden = !isMatch;
        });
      };

      buttons.forEach((btn) => {
        btn.addEventListener("click", () => {
          activate(btn.getAttribute("data-pricing-tab"));
        });
      });
    });
  }

  function initWorkFilters() {
    const buttons = document.querySelectorAll("[data-work-filter]");
    const cards = document.querySelectorAll("[data-work-item]");
    const counter = document.querySelector("[data-work-count]");
    if (!buttons.length || !cards.length) return;

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const filterVal = btn.getAttribute("data-work-filter");
        buttons.forEach((b) => b.classList.toggle("is-active", b === btn));
        let shown = 0;
        cards.forEach((card) => {
          const type = card.getAttribute("data-record-type");
          const visible = filterVal === "ALL" || type === filterVal;
          card.hidden = !visible;
          if (visible) shown += 1;
        });
        if (counter) {
          counter.textContent = String(shown);
        }
      });
    });
  }

  function initAccordions() {
    const triggers = document.querySelectorAll("[data-vmd-accordion]");
    triggers.forEach((btn) => {
      btn.addEventListener("click", () => {
        const panelId = btn.getAttribute("aria-controls");
        const panel = panelId ? document.getElementById(panelId) : null;
        if (!panel) return;
        const expanded = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", expanded ? "false" : "true");
        panel.hidden = expanded;
      });
    });
  }

  function initSpotlight() {
    if (!finePointer || prefersReducedMotion) return;
    document.querySelectorAll(".vmd-spotlight").forEach((card) => {
      card.addEventListener("pointermove", (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty("--mx", `${x}px`);
        card.style.setProperty("--my", `${y}px`);
        const rx = ((y / rect.height) - 0.5) * -5;
        const ry = ((x / rect.width) - 0.5) * 5;
        card.style.setProperty("--rx", `${rx.toFixed(2)}deg`);
        card.style.setProperty("--ry", `${ry.toFixed(2)}deg`);
      });
      card.addEventListener("pointerleave", () => {
        card.style.setProperty("--rx", "0deg");
        card.style.setProperty("--ry", "0deg");
      });
    });
  }

  function showToast(message) {
    const existing = document.querySelector(".vmd-toast");
    if (existing) existing.remove();
    const toast = document.createElement("div");
    toast.className = "vmd-toast";
    toast.setAttribute("role", "status");
    toast.innerHTML = `<div class="d-flex align-items-start gap-2"><i class="bi bi-check-circle-fill text-info fs-5"></i><div><strong class="d-block">Brief Received</strong><span class="small">${message}</span></div></div>`;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 6000);
  }

  function initConsultationModal() {
    const modalEl = document.getElementById("vmdConsultationModal");
    if (!modalEl) return;
    const form = modalEl.querySelector("#vmdModalForm");
    if (!form) return;

    // Context-aware prefill when clicking package or regional CTAs
    document.addEventListener("click", (e) => {
      const trigger = e.target.closest("[data-vmd-modal-trigger]");
      if (!trigger) return;
      const track = trigger.getAttribute("data-vmd-track");
      const country = trigger.getAttribute("data-vmd-country");
      const tier = trigger.getAttribute("data-vmd-tier");
      const service = trigger.getAttribute("data-vmd-service");

      const trackSelect = form.querySelector("[name='buyer_track']");
      const countrySelect = form.querySelector("[name='country_interest']");
      const dialSelect = form.querySelector("[name='country_dial_code']");
      const msgBox = form.querySelector("[name='message']");

      if (track && trackSelect) trackSelect.value = track;
      if (country && countrySelect) {
        countrySelect.value = country;
        const dialMap = { AE: "+971", US: "+1", IN: "+91" };
        if (dialSelect && dialMap[country]) dialSelect.value = dialMap[country];
      }
      if (service) {
        const cb = form.querySelector(`input[name='services_interested'][value='${service}']`);
        if (cb) cb.checked = true;
      }
      if (tier && msgBox && !msgBox.value.includes(tier)) {
        msgBox.value = `Interested in: ${tier}\n\n` + msgBox.value;
      }
    });

    const errorBanner = form.querySelector("[data-vmd-form-errors]");
    const successBox = modalEl.querySelector("[data-vmd-form-success]");
    const submitBtn = form.querySelector("button[type='submit']");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!submitBtn || submitBtn.disabled) return;

      const originalLabel = submitBtn.innerHTML;
      submitBtn.disabled = true;
      submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Sending Brief...`;

      if (errorBanner) {
        errorBanner.classList.add("d-none");
        errorBanner.textContent = "";
      }
      form.querySelectorAll(".is-invalid").forEach((el) => el.classList.remove("is-invalid"));

      try {
        const formData = new FormData(form);
        const csrfInput = form.querySelector("input[name='csrfmiddlewaretoken']");
        const response = await fetch(form.getAttribute("action"), {
          method: "POST",
          headers: {
            "X-CSRFToken": csrfInput ? csrfInput.value : "",
            "X-Requested-With": "XMLHttpRequest",
          },
          body: formData,
        });
        const payload = await response.json();

        if (response.ok && payload.success) {
          form.classList.add("d-none");
          if (successBox) successBox.classList.remove("d-none");
          showToast(payload.message || "We will respond within 4 business hours.");
        } else {
          const errors = payload.errors || {};
          const msgs = [];
          Object.entries(errors).forEach(([field, list]) => {
            const input = form.querySelector(`[name='${field}']`);
            if (input) input.classList.add("is-invalid");
            if (Array.isArray(list)) msgs.push(...list);
          });
          if (errorBanner) {
            errorBanner.textContent = msgs[0] || "Please check highlighted fields and resubmit.";
            errorBanner.classList.remove("d-none");
          }
        }
      } catch (_err) {
        // Fallback smoothly to full-page submission if fetch network fails
        form.submit();
      } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalLabel;
      }
    });
  }

  function initHeroParallax() {
    if (!finePointer || prefersReducedMotion) return;
    const stage = document.querySelector("[data-hero-parallax]");
    const target = document.querySelector("[data-hero-parallax-target]");
    if (!stage || !target) return;

    stage.addEventListener("pointermove", (e) => {
      const rect = stage.getBoundingClientRect();
      const nx = (e.clientX - rect.left) / rect.width - 0.5;
      const ny = (e.clientY - rect.top) / rect.height - 0.5;
      target.style.transform = `rotateX(${(-ny * 6).toFixed(2)}deg) rotateY(${(nx * 8).toFixed(2)}deg)`;
    });
    stage.addEventListener("pointerleave", () => {
      target.style.transform = "rotateX(0deg) rotateY(0deg)";
    });
  }

  function initGlobalMap() {
    const globe = document.querySelector("[data-global-map]");
    if (!globe) return;

    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      globe.classList.add("is-drawn");
    } else {
      const obs = new IntersectionObserver(
        (entries, o) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              globe.classList.add("is-drawn");
              o.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.25 }
      );
      obs.observe(globe);
    }

    const nodes = globe.querySelectorAll("[data-market-node]");
    const routes = globe.querySelectorAll(".vmd-route-path");
    const routeMap = { uae: ["in-ae"], usa: ["in-us"], india: ["in-ae", "in-us"] };

    const setActive = (market) => {
      if (!market) {
        globe.removeAttribute("data-active-market");
        nodes.forEach((n) => {
          n.classList.remove("is-active");
          n.setAttribute("aria-pressed", "false");
        });
        routes.forEach((r) => r.classList.remove("is-highlighted"));
        return;
      }
      globe.setAttribute("data-active-market", market);
      const activeRoutes = routeMap[market] || [];
      nodes.forEach((n) => {
        const match = n.getAttribute("data-market-node") === market;
        n.classList.toggle("is-active", match);
        n.setAttribute("aria-pressed", match ? "true" : "false");
      });
      routes.forEach((r) => {
        r.classList.toggle("is-highlighted", activeRoutes.includes(r.getAttribute("data-route")));
      });
    };

    nodes.forEach((btn) => {
      const market = btn.getAttribute("data-market-node");
      btn.addEventListener("mouseenter", () => setActive(market));
      btn.addEventListener("focus", () => setActive(market));
      btn.addEventListener("mouseleave", () => setActive(null));
      btn.addEventListener("blur", () => setActive(null));
      btn.addEventListener("click", () => {
        const current = globe.getAttribute("data-active-market");
        setActive(current === market ? null : market);
      });
    });
  }

  function initScrollWire() {
    if (prefersReducedMotion) return;
    const wire = document.querySelector("[data-scroll-wire]");
    if (!wire || typeof wire.getTotalLength !== "function") return;
    const len = wire.getTotalLength();
    wire.style.strokeDasharray = `${len}`;
    wire.style.strokeDashoffset = `${len}`;

    let ticking = false;
    const update = () => {
      const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
      const progress = maxScroll > 0 ? Math.min(1, Math.max(0, window.scrollY / maxScroll)) : 0;
      wire.style.strokeDashoffset = `${(len * (1 - progress)).toFixed(1)}`;
      ticking = false;
    };
    window.addEventListener("scroll", () => {
      if (!ticking) {
        window.requestAnimationFrame(update);
        ticking = true;
      }
    }, { passive: true });
    update();
  }

  document.addEventListener("DOMContentLoaded", () => {
    initNavbarScroll();
    initMobileDrawer();
    initScrollReveal();
    initHeroConsoleTabs();
    initHeroParallax();
    initGlobalMap();
    initScrollWire();
    initPricingTabs();
    initWorkFilters();
    initAccordions();
    initSpotlight();
    initConsultationModal();
  });
})();
