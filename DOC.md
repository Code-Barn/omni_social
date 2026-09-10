   Canonical Footer & Mascot Architecture Audit
  (iyou_poly)

  Execution Mode: 100% Read-Only Inspection (Zero
  File Modifications)
  ──────
  ### Audit Target 1: Footer Template
  (templates/includes/_footer.html)

  #### Raw Source Code

    {% load static %}
    <footer class="mt-auto border-t border-slate-
  200 dark:border-gray-800/80 bg-white/50
  dark:bg-[#0B0F19]/50 backdrop-blur-sm py-10
  transition-colors duration-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6
  lg:px-8 flex flex-col items-center justify-
  center text-center">

        <!-- Prominent Mascot Presentation -->
        <div class="relative group mb-4">
          <!-- Light Mode Mascot -->
          <img
            src="{% static
  'img/poly_mascot_light.png' %}"
            alt="Polly the Consensus Parrot"
            class="h-20 w-20 sm:h-24 sm:w-24
  rounded-2xl object-cover shadow-md border
  border-slate-200 dark:border-transparent block
  dark:hidden group-hover:scale-105 transition-
  transform duration-200"
          />
          <!-- Dark Mode Mascot -->
          <img
            src="{% static 'img/poly_mascot_dark.
  png' %}"
            alt="Polly the Consensus Parrot"
            class="h-20 w-20 sm:h-24 sm:w-24
  rounded-2xl object-cover shadow-lg border
  border-transparent dark:border-gray-800 hidden
  dark:block group-hover:scale-105 transition-
  transform duration-200"
          />
        </div>

        <!-- Brand & Mission Statement -->
        <div class="space-y-1 max-w-md">
          <div class="flex items-center justify-
  center gap-1.5 font-bold tracking-tight">
            <span class="text-slate-400
  dark:text-slate-500">iyou</span><span
  class="text-purple-600 dark:text-purple-
  400">_poly</span>
            <span class="text-xs font-mono font-
  normal px-2 py-0.5 rounded-full bg-purple-100
  dark:bg-purple-950/60 text-purple-700
  dark:text-purple-300 border border-purple-200
  dark:border-purple-800/60 ml-1">
              v2.0 Greenfield
            </span>
          </div>
          <p class="text-xs font-mono text-slate-
  500 dark:text-slate-400">
            Stateless Consensus Engine & Merkle-
  Sealed Democratic Ledger
          </p>
        </div>

        <!-- Protocol & Network Metadata -->
        <div class="mt-6 flex flex-wrap items-
  center justify-center gap-x-4 gap-y-1 text-
  [11px] font-mono text-slate-400 dark:text-
  slate-500">
          <span>Relay: <span class="text-slate-
  600 dark:text-slate-400">ws://127.0.0.
  1:9003</span></span>
          <span>•</span>
          <span>Enclave Bridge: <span
  class="text-slate-600 dark:text-slate-400">127.
  0.0.1:9001</span></span>
          <span>•</span>
          <span>License: <span class="text-slate-
  600 dark:text-slate-400">AGPL-3.0</span></span>
        </div>

      </div>
    </footer>

  #### Architectural Breakdown

  1. Container & Layout:
      • Outermost tag: <footer class="mt-auto
      border-t border-slate-200 dark:border-gray-
      800/80 bg-white/50 dark:bg-[#0B0F19]/50
      backdrop-blur-sm py-10 transition-colors
      duration-200">
      • Sticky contract hook: mt-auto pushes the
      footer to the bottom of the flex column.
      • Surface styling: Glassmorphic translucent
      surfaces (bg-white/50 dark:bg-[#0B0F19]/50
      backdrop-blur-sm).
      • Inner container: max-w-7xl mx-auto px-4
      sm:px-6 lg:px-8 flex flex-col items-center
      justify-center text-center.
  2. Mascot Presentation:
      • Mascot wrapper: <div class="relative
      group mb-4"> establishes the hover group.
      • Dual-image theme toggling:
          • Light mode: block dark:hidden
          referencing poly_mascot_light.png.
          • Dark mode: hidden dark:block
          referencing poly_mascot_dark.png.
      • Dimensions: h-20 w-20 sm:h-24 sm:w-24
      (80px square on mobile, 96px on sm:
      breakpoints).
      • Appearance: rounded-2xl object-cover
      transition-transform duration-200 group-
      hover:scale-105.
      • Light treatment: shadow-md border border-
      slate-200 dark:border-transparent.
      • Dark treatment: shadow-lg border border-
      transparent dark:border-gray-800.
      • Accessible metadata: alt="Polly the
      Consensus Parrot".
  3. Brand Lockup & Protocol Metadata:
      • Lockup: Dual-tone typography (iyou in
      text-slate-400 dark:text-slate-500, _poly
      in text-purple-600 dark:text-purple-400
      font-bold tracking-tight).
      • Version badge: text-xs font-mono font-
      normal px-2 py-0.5 rounded-full bg-purple-
      100 dark:bg-purple-950/60 text-purple-700
      dark:text-purple-300 border border-purple-
      200 dark:border-purple-800/60 ml-1
      displaying v2.0 Greenfield.
      • Subtitle: text-xs font-mono text-slate-
      500 dark:text-slate-400 ("Stateless
      Consensus Engine & Merkle-Sealed Democratic
      Ledger").
      • Telemetry strip: mt-6 flex flex-wrap
      items-center justify-center gap-x-4 gap-y-1
      text-[11px] font-mono text-slate-400
      dark:text-slate-500 reporting Relay
      endpoint (ws://127.0.0.1:9003), Enclave
      Bridge (127.0.0.1:9001), and License (AGPL-
      3.0).

  ──────
  ### Audit Target 2: Base Layout Sticking
  Contract (templates/base.html)

  #### Layout Implementation Snippet

    <body class="flex flex-col min-h-screen bg-
  slate-50 dark:bg-[#080B11] text-slate-900
  dark:text-slate-100 antialiased transition-
  colors duration-200 pt-1">
      <!-- Layer 0: Sovereign Ecosystem Bar -->
      {% include "includes/_ecosystem_bar.html"
  %}

      <!-- Layer 1: Identity & Brand Header -->
      {% include "includes/_standard_header.html"
  %}

      <!-- Layer 2: Scoped Utility Ribbon -->
      {% include "includes/_nav.html" %}

      <!-- Flash Messages -->
      ...

      <!-- Main Content Flow -->
      <main class="max-w-7xl mx-auto px-4 sm:px-6
  lg:px-8 py-6 flex-1 w-full">
        {% block content %}{% endblock %}
      </main>

      <!-- Footer -->
      {% include "includes/_footer.html" %}

      ...
    </body>

  #### Sticky-Footer Contract

  1. Body Level: <body> applies flex flex-col
  min-h-screen, guaranteeing the root shell spans
  at least 100% of the viewport height.
  2. Main Expansion: <main> applies flex-1 w-full,
  taking up all remaining vertical space when
  content is sparse.
  3. Footer Margin: <footer> applies mt-auto,
  anchoring it cleanly to the floor regardless of
  screen height.
  4. Mounting Order:
      • {% include "includes/_footer.html" %} is
      mounted immediately following </main>.
      • Positioned before theme switcher scripts,
      Service Worker registration, and closing
      </body>.

  ──────
  ### Audit Target 3: Static Asset Organization
  (static/img/)

  #### Mascot Asset Inventory

   File │ … │ Dime… │ Size │ Path │ Template St…
  ──────┼───┼───────┼──────┼──────┼──────────────
   Ligh │ P │ 281×2 │ ~87  │ poly_mascot_light.png
│ {% static
   t    │ N │ 84    │ KB   │      │ 'img/poly_ma
   Masc │ G │       │      │      │ scot_light.p
   ot   │   │       │      │      │ ng' %}
        │   │       │      │      │
        │   │       │      │      │
   Dark │ P │ 281×2 │ ~84  │ poly_mascot_dark.png │
{% static
   Masc │ N │ 84    │ KB   │      │ 'img/poly_ma
   ot   │ G │       │      │      │ scot_dark.pn
        │   │       │      │      │ g' %}
        │   │       │      │      │

  Both assets resolve through Django's static
  collection pipeline into staticfiles/img/ with
  WhiteNoise fingerprinting support.
  ──────
  ### Audit Target 4: Automated Test Assertions
  (tests/voting/test_ui.py)

  #### Extracted Test Method

        def test_mascot_footer_renders(self,
  client):
            response = client.get("/",
  HTTP_HOST="poly.iyou.me")
            assert response.status_code == 200
            content = response.content.
  decode("utf-8")

            # Verify mascot images are present in
  the response
            assert "poly_mascot_light.png" in
  content
            assert "poly_mascot_dark.png" in
  content

            # Verify alt text is present
            assert "Polly the Consensus Parrot"
  in content

            # Verify mascot is inside <footer>
  rather than <nav>
            assert "<nav" in content
            nav_section = content.split("<nav",
  1)[1].split("</nav>", 1)[0]
            assert "poly_mascot" not in
  nav_section

            assert "<footer" in content
            footer_section = content.
  split("<footer", 1)[1].split("</footer>", 1)[0]
            assert "poly_mascot_light.png" in
  footer_section
            assert "poly_mascot_dark.png" in
  footer_section
            assert "Polly the Consensus Parrot"
  in footer_section

  #### Assertions Enforced

  1. Asset Inclusion: Both poly_mascot_light.png
  and poly_mascot_dark.png must be rendered in
  the HTML stream.
  2. Accessibility: Polly the Consensus Parrot
  must be present as the alt tag description.
  3. Architectural Placement Exclusion: Mascot
  markup is forbidden inside navigation ribbons
  (<nav>).
  4. Encapsulation: Mascot elements must reside
  strictly within <footer>...</footer>.
