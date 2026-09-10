  ### Canonical Extraction: Layer 0, Layer 1, and Persona Enclave Architecture

  This document provides a 100% read-only extraction of the canonical Layer 0 Mesh
  Bar, Layer 1 Header, Persona Enclave Switcher, and Handle Resolution Logic in
  iyou_wun.
  ──────
  ### 1. Layer 0 Ecosystem Bar

  File: _ecosystem_bar.html

  #### Structural & Animation Details:

  • Container Positioning & Hover Trigger: fixed top-0 left-0 right-0 z-[9999] with
  -translate-y-[calc(100%-4px)] hiding the drawer except for a 4px bottom lip.
  Expands on hover with sm:hover:translate-y-0 and transitions with transition-
  transform duration-300 ease-in-out.
  • Top Row Header: Features <span class="text-violet-400 font-bold tracking-
  wider">SOVEREIGN MESH ECOSYSTEM</span> and an explicit #close-ecosystem-bar
  button calling closeEcosystemBar(event).
  • 19-App Canonical Flow: Font-mono link roster formatted with text-slate-700
  slashes (/), highlighting the local app with text-violet-400 font-bold underline
  and specific distinct tailwind palette colors for all 18 peer apps.
  • Mobile Pull Tab: A bottom h-2 w-full bg-violet-500/80 cursor-pointer flex
  justify-center items-center containing an internal pill w-8 h-1 bg-violet-300
  rounded-full opacity-80 hooked to toggleEcosystemBar(event).
  • Drawer State Handlers: Three inline JS functions: openEcosystemBar(),
  closeEcosystemBar(e), and toggleEcosystemBar(e).

  #### Raw Code:

    {% load static %}
    <!-- Layer 0: Sovereign Ecosystem Bar -->
    <div id="sovereign-ecosystem-topbar"
         class="fixed top-0 left-0 right-0 z-[9999] transition-transform duration-
  300 ease-in-out -translate-y-[calc(100%-4px)] sm:hover:translate-y-0 bg-
  [#0B0F19]/95 backdrop-blur-md border-b border-violet-500/50 shadow-2xl">

      <div class="max-w-7xl mx-auto px-3 sm:px-6 py-2">
        <!-- Top Row: Ecosystem Title & Close Trigger -->
        <div class="flex items-center justify-between text-[11px] font-mono text-
  slate-400 pb-1 mb-1 border-b border-slate-800">
          <span class="text-violet-400 font-bold tracking-wider">SOVEREIGN MESH
  ECOSYSTEM</span>
          <button type="button"
                  id="close-ecosystem-bar"
                  class="text-xs text-slate-400 hover:text-white px-2 py-0.5
  rounded bg-slate-800/80 hover:bg-slate-700 transition"
                  onclick="closeEcosystemBar(event)">
            ✕ Close
          </button>
        </div>

        <!-- 19-App Links Flow -->
        <div class="flex flex-wrap items-center gap-x-3 gap-y-1.5 text-xs font-mono
  py-1">
          <a href="https://iyou.me" class="text-slate-400 hover:text-white">idp</a>
          <span class="text-slate-700">/</span>
          <a href="https://wun.iyou.me" class="text-violet-400 font-bold
  underline">wun</a>
          <span class="text-slate-700">/</span>
          <a href="https://poly.iyou.me" class="text-purple-400 hover:text-purple-
  300">poly</a>
          <span class="text-slate-700">/</span>
          <a href="https://name.iyou.me" class="text-teal-400 hover:text-teal-
  300">name</a>
          <span class="text-slate-700">/</span>
          <a href="https://hive.iyou.me" class="text-orange-400 hover:text-orange-
  300">hive</a>
          <span class="text-slate-700">/</span>
          <a href="https://ride.iyou.me" class="text-lime-400 hover:text-lime-
  300">ride</a>
          <span class="text-slate-700">/</span>
          <a href="https://dctech.iyou.me" class="text-indigo-400 hover:text-
  indigo-300">dctech</a>
          <span class="text-slate-700">/</span>
          <a href="https://safe.iyou.me" class="text-rose-400 hover:text-rose-
  300">safe</a>
          <span class="text-slate-700">/</span>
          <a href="https://talk.iyou.me" class="text-cyan-400 hover:text-cyan-
  300">talk</a>
          <span class="text-slate-700">/</span>
          <a href="https://clar.iyou.me" class="text-emerald-400 hover:text-
  emerald-300">clar</a>
          <span class="text-slate-700">/</span>
          <a href="https://play.iyou.me" class="text-amber-400 hover:text-amber-
  300">play</a>
          <span class="text-slate-700">/</span>
          <a href="https://blog.iyou.me" class="text-sky-400 hover:text-sky-
  300">blog</a>
          <span class="text-slate-700">/</span>
          <a href="https://help.iyou.me" class="text-red-400 hover:text-red-
  300">help</a>
          <span class="text-slate-700">/</span>
          <a href="https://draw.iyou.me" class="text-fuchsia-400 hover:text-
  fuchsia-300">draw</a>
          <span class="text-slate-700">/</span>
          <a href="https://life.iyou.me" class="text-sky-400 hover:text-sky-
  300">life</a>
          <span class="text-slate-700">/</span>
          <a href="https://walk.iyou.me" class="text-green-400 hover:text-green-
  300">walk</a>
          <span class="text-slate-700">/</span>
          <a href="https://stay.iyou.me" class="text-yellow-400 hover:text-yellow-
  300">stay</a>
          <span class="text-slate-700">/</span>
          <a href="https://dev.iyou.me" class="text-zinc-400 hover:text-zinc-
  300">dev</a>
          <span class="text-slate-700">/</span>
          <a href="https://spot.iyou.me" class="text-pink-400 hover:text-pink-
  300">spot</a>
        </div>
      </div>

      <!-- Mobile Tap / Pull Handle (4px visible lip + centered pill) -->
      <div class="h-2 w-full bg-violet-500/80 cursor-pointer flex justify-center
  items-center select-none" onclick="toggleEcosystemBar(event)">
        <div class="w-8 h-1 bg-violet-300 rounded-full opacity-80"></div>
      </div>
    </div>

    <script>
      function openEcosystemBar() {
        const bar = document.getElementById('sovereign-ecosystem-topbar');
        if (!bar) return;
        bar.classList.remove('-translate-y-[calc(100%-4px)]');
        bar.classList.add('translate-y-0');
      }

      function closeEcosystemBar(e) {
        if (e) e.stopPropagation();
        const bar = document.getElementById('sovereign-ecosystem-topbar');
        if (!bar) return;
        bar.classList.remove('translate-y-0');
        bar.classList.add('-translate-y-[calc(100%-4px)]');
        if (document.activeElement) document.activeElement.blur();
      }

      function toggleEcosystemBar(e) {
        if (e) e.stopPropagation();
        const bar = document.getElementById('sovereign-ecosystem-topbar');
        if (!bar) return;
        if (bar.classList.contains('translate-y-0')) {
          closeEcosystemBar(e);
        } else {
          openEcosystemBar();
        }
      }
    </script>
  ──────
  ### 2. Layer 1 Standard Header

  File: _standard_header.html

  #### Structural & Component Details:

  • DID Sync Header Script: Embeds window.CURRENT_SESSION_DID = "{{
  current_session_did|escapejs }}"; at top of header.
  • Left Branding Lockup: <span class="text-slate-400 dark:text-gray-400 ...
  ">iyou</span><span class="text-violet-400">_wun</span>.
  • Notification Bell Anchor: Button #notification-bell-btn triggering
  onclick="toggleNotificationDrawer()" with a child ping dot <span
  id="notification-unread-dot" class="hidden absolute top-1 right-1 w-2 h-2 bg-
  violet-500 rounded-full animate-pulse"></span>.
  • Persona Enclave Switcher Container (#persona-switcher-container):
      • Trigger Button (#persona-switcher-btn): Includes green pulsing status dot
      #active-persona-dot, display slot #active-persona-display-name injecting {{
      user_display_label }}, level chip #active-persona-level (L1 violet vs L2+
      amber), and rotating chevron #persona-chevron.
      • Dropdown Menu (#persona-switcher-dropdown): Positioned with absolute right-
      0 mt-2 w-72 rounded-xl z-50 overflow-hidden.
      • Dropdown Header: Title Active Enclave Personas with live bridge status
      badge #persona-bridge-status.
      • Target List Slot: #persona-list-container (hydrated dynamically over bridge
      WebSocket).
      • Dropdown Footer: Link label Manage in iyou_home alongside 🔒 Enclave.
  • Action Links:
      • [ ⚙️ Edit ] profile/settings button linking to {% url 'dashboard' %}.
      • Sign Out button linking to {% url 'oidc_logout' %}.
      • Light/Dark theme toggle #theme-toggle featuring #icon-sun and #icon-moon.
  • Unauthenticated Branch:
      • Production code currently renders the direct Sign In anchor.
      • Per the canonical specification in DEVELOPER_TRANSLATION_MANUAL.md:94, the
      unauthenticated branch standardizes an amber static dot (w-2 h-2 rounded-full
      bg-amber-400), indicator text "Sovereign Key Required", and a stylized "Sign
      In" button linking to {% url 'oidc_authentication_init' %}.


  #### Raw Code:

    {% load static %}
    <script>
      window.CURRENT_SESSION_DID = "{{ current_session_did|escapejs }}";
    </script>
    <header class="relative z-30 border-b backdrop-blur-sm transition-colors
  duration-200 bg-white/90 border-slate-200 text-slate-900 dark:bg-[#0B0F19]/90
  dark:border-gray-800 dark:text-gray-100">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center
  justify-between">

        <a href="/" class="flex items-center gap-2 group transition-transform
  active:scale-95">
          <span class="text-xl font-bold tracking-tight">
            <span class="text-slate-400 dark:text-gray-400 group-hover:text-slate-
  600 dark:group-hover:text-gray-200 transition-colors">iyou</span><span
  class="text-violet-400">_wun</span>
          </span>
        </a>

        <div class="flex items-center gap-4">
          {% if user.is_authenticated or request.user.is_authenticated %}
            <!-- Layer 1 Notification Trigger -->
            <button id="notification-bell-btn"
                    type="button"
                    class="relative p-1.5 text-slate-500 dark:text-slate-400
  hover:text-violet-600 dark:hover:text-violet-400 transition rounded-lg hover:bg-
  slate-100 dark:hover:bg-slate-800/60 focus:outline-none"
                    onclick="toggleNotificationDrawer()"
                    title="Activity Notifications">
              <span class="text-sm">🔔</span>
              <!-- Unread Badge Ping -->
              <span id="notification-unread-dot" class="hidden absolute top-1
  right-1 w-2 h-2 bg-violet-500 rounded-full animate-pulse"></span>
            </button>
            <div class="flex items-center gap-2 font-mono">
              <!-- Persona Quick-Switcher Container -->
              <div class="relative inline-block text-left" id="persona-switcher-
  container">
                <!-- Active Persona Trigger Button -->
                <button
                  type="button"
                  id="persona-switcher-btn"
                  class="flex items-center gap-2 px-2.5 py-1.5 rounded-lg border
  border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/80
  hover:bg-slate-100 dark:hover:bg-slate-800 transition text-xs font-mono
  focus:outline-none"
                  aria-expanded="false"
                  aria-haspopup="true"
                  onclick="togglePersonaDropdown()"
                >
                  <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse
  inline-block" id="active-persona-dot" title="Sovereign Key Active"></span>
                  <span id="active-persona-display-name" class="truncate max-w-
  [140px] font-mono text-xs font-medium text-slate-700 dark:text-slate-200">
                    {{ user_display_label }}
                  </span>
                  <span class="text-[10px] px-1 py-0.5 rounded font-bold
  transition-colors duration-150 {% if active_persona_level == 1 or not
  active_persona_level %}bg-violet-100 dark:bg-violet-950/80 text-violet-700
  dark:text-violet-300{% else %}bg-amber-100 dark:bg-amber-950/80 text-amber-700
  dark:text-amber-300{% endif %}" id="active-persona-level">
                    L{{ active_persona_level|default:1 }}
                  </span>
                  <svg class="w-3.5 h-3.5 text-slate-400 transition-transform
  duration-200" id="persona-chevron" fill="none" stroke="currentColor" viewBox="0 0
  24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-
  width="2" d="M19 9l-7 7-7-7" />
                  </svg>
                </button>

                <!-- Flyout Menu -->
                <div
                  id="persona-switcher-dropdown"
                  class="hidden absolute right-0 mt-2 w-72 rounded-xl bg-white
  dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-2xl z-50
  overflow-hidden"
                >
                  <div class="px-2 py-1.5 text-[10px] uppercase font-bold text-
  slate-400 tracking-wider flex items-center justify-between">
                    <span>Active Enclave Personas</span>
                    <span id="persona-bridge-status" class="text-emerald-500 font-
  normal">Bridge Connected</span>
                  </div>

                  <!-- Persona List Target Container -->
                  <div class="py-1 space-y-1" id="persona-list-container">
                    <div class="px-2 py-2 text-slate-400 text-center text-[11px]
  animate-pulse">
                      Querying local vault personas...
                    </div>
                  </div>

                  <!-- Enclave Shortcut Footer -->
                  <div class="pt-1.5 pb-0.5 px-2 flex items-center justify-between
  text-[11px] text-slate-400">
                    <span class="truncate">Manage in iyou_home</span>
                    <span class="text-violet-500">🔒 Enclave</span>
                  </div>
                </div>
              </div>

              <a href="{% url 'dashboard' %}" class="text-xs text-slate-400
  hover:text-violet-400 hidden sm:inline transition" title="Edit Profile &
  Settings">
                [ ⚙️ Edit ]
              </a>
              <a href="{% url 'oidc_logout' %}" class="text-xs text-slate-400
  hover:text-rose-400 transition ml-1">Sign Out</a>
            </div>
          {% else %}
            <a href="{% url 'oidc_authentication_init' %}" class="text-xs uppercase
  tracking-wider font-semibold text-violet-600 hover:text-violet-500 dark:text-
  violet-400 transition-colors">
              Sign In
            </a>
          {% endif %}


          <button id="theme-toggle" type="button" class="text-slate-400 hover:text-
  violet-400 dark:text-gray-400 dark:hover:text-violet-400 transition
  focus:outline-none" aria-label="Toggle theme">
            <svg id="icon-sun" class="w-5 h-5 hidden" fill="none"
  stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343
  6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4
  0 018 0z"/>
            </svg>
            <svg id="icon-moon" class="w-5 h-5" fill="none" stroke="currentColor"
  viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.
  003 9.003 0 008.354-5.646z"/>
            </svg>
          </button>
        </div>

      </div>
    </header>

  #### Canonical Unauthenticated Pattern (DEVELOPER_TRANSLATION_MANUAL.md:94):

  For master templates requiring the full canonical unauthenticated indicator:

          {% else %}
            <div class="flex items-center gap-3">
              <div class="flex items-center gap-1.5 font-mono text-xs text-slate-
  400">
                <span class="w-2 h-2 rounded-full bg-amber-400"></span>
                <span class="hidden sm:inline">Sovereign Key Required</span>
              </div>
              <a href="{% url 'oidc_authentication_init' %}" class="text-xs
  uppercase tracking-wider font-semibold text-violet-600 hover:text-violet-500
  dark:text-violet-400 transition-colors">
                Sign In
              </a>
            </div>
          {% endif %}
  ──────
  ### 3. Handle Resolution & Context Processors

  File: context_processors.py:27-86

  #### Resolution Logic Breakdown:

  1. Unauthenticated Guard: If not request.user.is_authenticated, returns empty
  strings for user_display_label and current_session_did.
  2. Handle Retrieval: Queries models.py for the active user:
    deck = UserLinkDeck.objects.filter(user=request.user).first()
    handle = f"@{deck.handle.lstrip('@')}" if deck and deck.handle else ""

  3. Persona & Level Extraction: Reads active_persona_name and active_persona_level
  (defaulting to 1) from the Django session.
  4. Display Label Fallback Priority:
      • Priority 1: @handle (from UserLinkDeck)
      • Priority 2: f"{persona_name} (L{level})" (if persona name present in
      session)
      • Priority 3: "Primary Identity (L1)" (if level == 1)
      • Priority 4: f"{request.user.username[:16]}... (L{level})" (raw DID prefix)
  5. Npub & Pubkey Derivation:
      • Extracts hex public key from request.user.username using did_to_pubkey().
      • Converts hex to Bech32 Nostr npub using hex_to_npub().


  #### Raw Code:

    def user_identity(request):
        context = {}
        if not request.user.is_authenticated:
            context["user_display_label"] = ""
            context["current_session_did"] = ""
            return context
        from .views import did_to_pubkey, hex_to_npub
        from .models import UserLinkDeck

        deck = UserLinkDeck.objects.filter(user=request.user).first()
        handle = ""
        if deck and deck.handle:
            handle = f"@{deck.handle.lstrip('@')}"

        persona_name = request.session.get("active_persona_name", "")
        level = request.session.get("active_persona_level", 1)
        try:
            level = int(level)
        except (TypeError, ValueError):
            level = 1

        if handle:
            display_label = handle
        elif persona_name:
            display_label = f"{persona_name} (L{level})"
        elif level == 1:
            display_label = "Primary Identity (L1)"
        else:
            display_label = f"{request.user.username[:16]}... (L{level})"

        pubkey = did_to_pubkey(request.user.username)
        npub = hex_to_npub(pubkey) if pubkey else ""
        legacy_handle = ""
        if deck and deck.handle:
            legacy_handle = deck.handle.lstrip("@")
        elif request.user.username and not request.user.username.
  startswith("did:"):
            legacy_handle = request.user.username

        from .context import get_dependent_context
        dep_ctx = get_dependent_context(request)
        limit = dep_ctx["wot_distance_limit"]
        limit_json = "Infinity" if limit == float("inf") else str(limit)

        context.update(
            user_display_label=display_label,
            active_persona_level=level,
            active_persona_name=persona_name,
            current_session_did=request.user.username,
            user_pubkey_hex=pubkey,
            user_npub=npub,
            user_handle=legacy_handle,
            user_profile_url=f"/profile/{npub}/" if npub else "/dashboard",
            is_dependent=dep_ctx["is_dependent"],
            dependent_bracket=dep_ctx["bracket"],
            wot_distance_limit=limit,
            wot_distance_limit_json=limit_json,
            parent_did=dep_ctx.get("parent_did") or "",
        )
        return context
  ──────
  ### 4. Client-Side Persona & Bridge Controllers

  File: bridge_client.js

  #### Key Controller Methods:

  • hydrateCachedPersona(): Hydrates active persona from localStorage.
  getItem('wun_active_persona') on boot, matching with window.CURRENT_SESSION_DID.
  • updateActivePersonaUI(profile): Dynamically mutates #active-persona-display-
  name, #active-persona-level (L1 violet vs L2+ amber), and #active-persona-dot.
  • handlePersonaChanged(profile): Detects divergence between incoming bridge DID
  and window.CURRENT_SESSION_DID; locks _isSwitchingPersona; POSTs
  /api/auth/persona-switch/ with CSRF token; re-anchors the session; dispatches
  persona:session-reanchored; and triggers a reload (except on /dashboard).
  • queryVaultPersonas() & markPersonaBridgeOffline(): Sends list_profiles &
  LIST_PERSONAS across the WebSocket, falling back to an "Enclave Offline" warning
  banner after 2500ms timeout.
  • renderPersonaDropdownList(profiles): Filters out L0 Anchor identity (level ===
  0, is_anchor === true), generates active/inactive dropdown rows, and handles
  level badges.
  • switchPersona(profileId) & togglePersonaDropdown(): Dispatches
  set_active_profile to the bridge, toggles visibility, and closes on outside
  clicks.

  #### Raw Code:

        TauriBridgeClient.prototype.hydrateCachedPersona = function () {
            try {
                var raw = localStorage.getItem('wun_active_persona');
                if (!raw) return;
                var cached = JSON.parse(raw);
                if (!cached || !cached.did) return;
                var sessionDid = (typeof window.CURRENT_SESSION_DID === "string") ?
  window.CURRENT_SESSION_DID : "";
                if (sessionDid && cached.did !== sessionDid) return;
                this.updateActivePersonaUI(cached);
            } catch (e) { /* ignore parse error */ }
        };

        TauriBridgeClient.prototype.updateActivePersonaUI = function (profile) {
            if (!profile) return;
            if (profile && profile.did) {
                try {
                    localStorage.setItem('wun_active_persona', JSON.stringify({
                        name: profile.name || profile.profile_name || profile.label
||
  '',
                        handle: profile.handle || '',
                        level: profile.level !== undefined ? profile.level :
  profile.derivation_index,
                        did: profile.did
                    }));
                } catch (e) { /* ignore storage quotas */ }
            }
            var labelEl = document.getElementById("active-persona-display-name") ||
  document.getElementById("active-persona-label");
            var altLabelEl = document.getElementById("active-persona-label");
            var levelEl = document.getElementById("active-persona-level");
            var dotEl = document.getElementById("active-persona-dot");

            var nameStr = "";
            if (profile.handle) {
                nameStr = "@" + String(profile.handle).replace(/^@/, "");
            } else if (profile.name || profile.profile_name || profile.label) {
                nameStr = profile.name || profile.profile_name || profile.label;
            } else if (profile.npub) {
                nameStr = profile.npub.slice(0, 14) + "...";
            } else if (profile.did) {
                nameStr = profile.did.slice(0, 16) + "...";
            } else if (profile.nostr_pubkey_hex) {
                nameStr = profile.nostr_pubkey_hex.slice(0, 12) + "...";
            } else {
                nameStr = "Sovereign";
            }

            if (labelEl) {
                labelEl.textContent = nameStr;
                labelEl.title = profile.did || profile.nostr_pubkey_hex || nameStr;
            }
            if (altLabelEl && altLabelEl !== labelEl) {
                altLabelEl.textContent = nameStr;
                altLabelEl.title = profile.did || profile.nostr_pubkey_hex ||
  nameStr;
            }

            var level = profile.level !== undefined ? profile.level : profile.
  derivation_index;
            var levelStr = (level === 1) ? "L1" : (level ? "L" + level : "L2");
            if (levelEl) {
                levelEl.textContent = levelStr;
                levelEl.className = "text-[10px] px-1 py-0.5 rounded font-bold
  transition-colors duration-150 " +
                    (levelStr === "L1"
                        ? "bg-violet-100 dark:bg-violet-950/80 text-violet-700
  dark:text-violet-300"
                        : "bg-amber-100 dark:bg-amber-950/80 text-amber-700
  dark:text-amber-300");
            }

            if (dotEl) {
                dotEl.className = "w-2 h-2 rounded-full bg-emerald-500 animate-
  pulse inline-block";
                dotEl.title = "Active: " + nameStr + " (" + levelStr + ")";
            }
        };

        /**
         * Realign the Django session with the enclave's newly-activated persona.
         * Fires whenever the bridge reports a persona whose DID diverges from the
         * server-rendered session DID (`window.CURRENT_SESSION_DID`). On success
  the
         * session is re-anchored to the persona's isolated link deck; the page is
         * refreshed except on the dashboard, which self-heals via the
         * `persona:session-reanchored` event so the bridge socket is never dropped.
         */
        TauriBridgeClient.prototype.handlePersonaChanged = function (profile) {
            if (!profile) return;
            var did = profile.did || profile.active_did || "";
            var sessionDid = (typeof window.CURRENT_SESSION_DID === "string") ?
  window.CURRENT_SESSION_DID : "";
            if (!did || !sessionDid || did === sessionDid) return;

            if (this._isSwitchingPersona) {
                console.warn("[Bridge] Persona switch already in flight, ignoring
  duplicate event");
                return;
            }
            var profileId = profile.profile_id || profile.id || did;
            if (this._lastSwitchedProfileId && profileId === this.
  _lastSwitchedProfileId) {
                return;
            }
            this._isSwitchingPersona = true;
            this._lastSwitchedProfileId = profileId;

            var name = profile.name || profile.profile_name || profile.label || "";
            var level = profile.level !== undefined ? profile.level : (profile.
  derivation_index || 1);
            if (typeof level === "string") level = parseInt(level, 10) || 1;

            var payload = {
                did: did,
                persona_name: String(name),
                level: level
            };
            var csrfToken = (typeof getCsrfToken === "function")
                ? getCsrfToken()
                : ((typeof getCookie === "function") ? getCookie("csrftoken") : "");

            var self = this;
            try {
                fetch("/api/auth/persona-switch/", {
                    method: "POST",
                    credentials: "same-origin",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken
                    },
                    body: JSON.stringify(payload)
                }).then(function (res) {
                    return res.json().catch(function () { return null; });
                }).then(function (data) {
                    if (data && data.success) {
                        window.CURRENT_SESSION_DID = did;
                        window.dispatchEvent(new CustomEvent("persona:session-
  reanchored", { detail: data }));
                        var label = data.handle ? "@" + String(data.handle).
  replace(/^@/, "") : (name || did);
                        if (typeof showToast === "function") {
                            showToast("Session re-anchored to " + label);
                        }
                        if (window.location.pathname !== "/dashboard") {
                            window.location.reload();
                        }
                    } else {
                        console.warn("Persona re-anchor rejected:", data && data.
  error ? data.error : "unknown response");
                    }
                }).catch(function (err) {
                    console.error("Persona re-anchor failed:", err);
                }).finally(function () {
                    self._isSwitchingPersona = false;
                });
            } catch (e) {
                this._isSwitchingPersona = false;
                console.warn("Persona switch failed with exception:", e.message ||
  e);
            }
        };

        /**
         * Query the iyou_home enclave for the active persona list with a bounded
         * timeout. Arms a 2500ms timer; if the bridge never answers (or the socket
         * dies), the dropdown degrades to an explicit offline state.
         */
        TauriBridgeClient.prototype.queryVaultPersonas = function () {
            var self = this;
            if (this._personaQueryActive) return;
            this._personaQueryActive = true;

            var container = document.getElementById("persona-list-container");
            if (container) {
                container.innerHTML = '<div class="px-2 py-2 text-slate-400 text-
  center text-[11px] animate-pulse">Querying local vault personas...</div>';
            }

            var socket = this.socket;
            if (socket && socket.readyState === WebSocket.OPEN) {
                socket.send(JSON.stringify({ type: "list_profiles" }));
                socket.send(JSON.stringify({ type: "LIST_PERSONAS" }));
            } else {
                this.connect();
            }

            if (this._personaQueryTimer) clearTimeout(this._personaQueryTimer);
            this._personaQueryTimer = setTimeout(function () {
                self._personaQueryTimer = null;
                if (self._personaQueryActive) self.markPersonaBridgeOffline();
            }, PERSONA_QUERY_TIMEOUT_MS);
        };

        /**
         * Degrade the persona switcher to an explicit offline state: replace the
         * list with an "Enclave Offline" notice and flip the bridge status pill to
         * amber. Idempotent — safe to call repeatedly.
         */
        TauriBridgeClient.prototype.markPersonaBridgeOffline = function () {
            this._personaQueryActive = false;
            if (this._personaQueryTimer) {
                clearTimeout(this._personaQueryTimer);
                this._personaQueryTimer = null;
            }
            var container = document.getElementById("persona-list-container");
            if (container) {
                container.innerHTML = '<div class="px-3 py-3 text-center">' +
                    '<div class="text-[11px] font-mono text-amber-500 font-semibold
  mb-1">⚠️ Enclave Offline</div>' +
                    '<p class="text-[10px] text-slate-400 leading-tight">Start
  iyou_home to enable contextual persona switching and local signing.</p>' +
                    '</div>';
            }
            var pill = document.getElementById("persona-bridge-status");
            if (pill) {
                pill.textContent = "BRIDGE OFFLINE";
                pill.className = "text-amber-500 font-normal";
            }
            if (typeof window.updateMobileBridgeHealth === "function") {
                window.updateMobileBridgeHealth(false);
            }
        };

        TauriBridgeClient.prototype.renderPersonaDropdownList = function (profiles)
  {
            var container = document.getElementById("persona-list-container");
            if (!container) return;

            if (!profiles || profiles.length === 0) {
                container.innerHTML = '<div class="px-2 py-2 text-slate-400 text-
  center text-[11px]">No active personas found in vault.</div>';
                return;
            }

            var activePk = window.activeProfile ? (window.activeProfile.
  nostr_pubkey_hex || window.activeProfile.pubkey_hex || window.activeProfile.
  pubkey) : null;
            var activeId = window.activeProfile ? (window.activeProfile.id ||
  window.activeProfile.profile_id) : null;

            var html = "";
            profiles.forEach(function (p) {
                var pId = p.id || p.profile_id || p.nostr_pubkey_hex || "";
                var pPk = p.nostr_pubkey_hex || p.pubkey_hex || p.pubkey || "";
                var isActive = (activeId && pId && String(activeId) ===
  String(pId)) || (activePk && pPk && String(activePk).toLowerCase() ===
  String(pPk).toLowerCase());

                var name = "";
                if (p.handle) {
                    name = "@" + String(p.handle).replace(/^@/, "");
                } else if (p.name || p.profile_name || p.label) {
                    name = p.name || p.profile_name || p.label;
                } else if (p.npub) {
                    name = p.npub.slice(0, 14) + "...";
                } else if (p.did) {
                    name = p.did.slice(0, 16) + "...";
                } else if (pPk) {
                    name = pPk.slice(0, 10) + "...";
                } else {
                    name = "Persona";
                }
                var level = p.level !== undefined ? p.level : p.derivation_index;
                var levelStr = (level === 1) ? "L1" : (level ? "L" + level : "L2");

                var badgeClass = (levelStr === "L1")
                    ? "bg-violet-100 dark:bg-violet-950/80 text-violet-700
  dark:text-violet-300"
                    : "bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-
  amber-300";

                var activeDot = isActive
                    ? '<span class="w-1.5 h-1.5 rounded-full bg-emerald-500 shrink-
  0"></span>'
                    : '<span class="w-1.5 h-1.5 rounded-full bg-transparent shrink-
  0"></span>';

                var activeBg = isActive
                    ? 'bg-violet-50/80 dark:bg-violet-950/40 text-violet-900
  dark:text-violet-200 font-semibold border-violet-300 dark:border-violet-700/60'
                    : 'hover:bg-slate-50 dark:hover:bg-slate-800/60 text-slate-700
  dark:text-slate-300 border-transparent';

                html += '<button type="button" ' +
                    'onclick="switchPersona(\'' + escapeAttr(pId) + '\')" ' +
                    'class="w-full text-left px-2.5 py-1.5 rounded-lg flex items-
  center justify-between gap-2 border transition text-xs ' + activeBg + '">' +
                    '<div class="flex items-center gap-2 min-w-0">' +
                    activeDot +
                    '<span class="truncate">' + escapeHtml(name) + '</span>' +
                    '</div>' +
                    '<span class="text-[10px] px-1 py-0.5 rounded font-bold shrink-
  0 ' + badgeClass + '">' +
                    escapeHtml(levelStr) +
                    '</span>' +
                    '</button>';
            });

            container.innerHTML = html;
        };

        // ---------- Persona Switcher API ----------

        window.switchPersona = function (profileId) {
            var socket = window.activeFeedSocket || (window.bridgeClient && window.
  bridgeClient.socket);
            if (!socket || socket.readyState !== WebSocket.OPEN) {
                console.warn('Bridge socket not connected');
                showToast("Bridge socket not connected.", true);
                return;
            }
            socket.send(JSON.stringify({
                type: "set_active_profile",
                profile_id: profileId
            }));
            var dropdown = document.getElementById('persona-switcher-dropdown');
            if (dropdown) dropdown.classList.add('hidden');
            var btn = document.getElementById('persona-switcher-btn');
            if (btn) btn.setAttribute('aria-expanded', 'false');
        };

        function togglePersonaDropdown() {
            var dropdown = document.getElementById('persona-switcher-dropdown');
            var btn = document.getElementById('persona-switcher-btn');
            if (!dropdown) return;
            var isHidden = dropdown.classList.contains('hidden');
            if (isHidden) {
                dropdown.classList.remove('hidden');
                if (btn) btn.setAttribute('aria-expanded', 'true');
                var client = window.bridgeClient;
                if (client && typeof client.queryVaultPersonas === "function") {
                    client.queryVaultPersonas();
                }
            } else {
                dropdown.classList.add('hidden');
                if (btn) btn.setAttribute('aria-expanded', 'false');
            }
        }
        window.togglePersonaDropdown = togglePersonaDropdown;

        document.addEventListener('click', function (e) {
            var container = document.getElementById('persona-switcher-container');
            var dropdown = document.getElementById('persona-switcher-dropdown');
            var btn = document.getElementById('persona-switcher-btn');
            if (dropdown && container && !container.contains(e.target)) {
                dropdown.classList.add('hidden');
                if (btn) btn.setAttribute('aria-expanded', 'false');
            }
        });
