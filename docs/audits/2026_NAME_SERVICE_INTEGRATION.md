# Name Service Integration Audit

**Audit initiated:** 2026-07-14
**Scope:** Structural audit of `iyou_name` (Django) and `iyou_name_rust` (Rust chart kernel) to isolate why chart generation has not integrated the Rust backend
**Status:** Open — awaiting inbound data from target repos

---

## 1. Authentication Compliance Status

> Track the 4 Ingress Federation Rules (see `docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md`)
> as applied to `iyou_name`.

### Rule Compliance Matrix

| Rule | Requirement | iyou_name Current State | Compliant |
|:---|:---|:---|:---|
| Rule 1 — Proxy Header | `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` in `settings.py` | *Pending verification* | — |
| Rule 2 — Public Client | Backend inherits `auth.Backend`, not `OIDCAuthenticationBackend`. No `OIDC_RP_CLIENT_SECRET`. | Backend is `PkceAuthMixin`-derived. No secret in codebase. | — |
| Rule 3 — State Relay | Callback overrides `get_backend_kwargs()`, not `get()`. Verifier forwarded via kwargs. | *Pending verification* — current callback implementation needs audit | — |
| Rule 4 — Profile Anchoring | `get_username()` pinned to `sub` claim. No email-based lookup. `ADMIN_DID` via `os.environ.get()`. | Custom `get_username` override exists. `os.environ.get("ADMIN_DID")` confirmed in code. | — |

### Auth Module Location

| Item | Path |
|:---|:---|
| PKCE utils | `apps/core/auth_pkce.py` (124 lines) |
| Auth backend | `apps/core/auth.py` |
| Auth security | `apps/core/auth_security.py` |
| Middleware | `apps/core/middleware.py` — `OIDCStatePruningMiddleware` |

### Session Contract

| Key | Storage | TTL | Pruning |
|:---|:---|:---|:---|
| `oidc_states` | Dict keyed by state → `{"code_verifier": str, "added_on": float}` | 300s | `prune_expired_verifiers()` via `PkceAuthMixin.prune()` |

### Open Auth Items

- [ ] Verify `SECURE_PROXY_SSL_HEADER` presence in `config/settings.py`
- [ ] Audit callback view for `get_backend_kwargs()` override vs `get()` override
- [ ] Confirm backend class hierarchy (is it `auth.Backend` or something else?)
- [ ] Confirm `user.save()` dirty-flag pattern (or lack thereof)
- [ ] Confirm `try/except requests.RequestException` on back-channel HTTP calls

---

## 2. Rust Service Bridge State

> How the Django app (`iyou_name`) is supposed to speak to the Rust crate
> (`iyou_name_rust` / `iyou_chart_kernel`).

### Current Integration Status: **NOT WIRED**

| Indicator | Status |
|:---|:---|
| `import iyou_chart_kernel` in any Python file | **Zero occurrences** |
| `iyou_chart_kernel` in `pyproject.toml` dependencies | **Not present** |
| Rust/PyO3 in `pyproject.toml` dependencies | **Not present** |
| `iyou_chart_kernel` in `settings.py` configuration | **Not present** |
| `.so` / `.dylib` compiled artifact in repo | **Not present** |
| Documentation references | `README.md` line 11, `docs/NAME_DEVELOPER_GUIDE.md` (extensive) |

### Planned Integration Path (from developer guide)

```
iyou_name_rust/ (build with maturin)
    ↓
    produces iyou_chart_kernel-0.1.0-cp3x-cp3x-*.whl
    ↓
    pip install iyou_chart_kernel-*.whl
    ↓
    import iyou_chart_kernel in Django views
    ↓
    iyou_chart_kernel.render_chart_from_json(
        generation, primary_json, ancestors_json, settings_json
    ) → bytes (PNG)
```

**This path has never been executed end-to-end.**

### Rust Crate Interface

**Single exposed function:**

```python
iyou_chart_kernel.render_chart_from_json(
    generation: int,        # 1-7
    primary_json: str,      # JSON PersonData
    ancestors_json: str,    # JSON AncestorData
    settings_json: str,     # JSON ChartSettings
) -> bytes                  # PNG image bytes
```

**Python exception mapping:**

| Rust Error | Python Exception | Trigger |
|:---|:---|:---|
| JSON deserialization failure | `PyValueError` | Malformed `primary_json`, `ancestors_json`, or `settings_json` |
| `ChartError` (any variant) | `PyRuntimeError` | Rendering pipeline failure |
| ImageMagick failure | `PyRuntimeError` (via `ChartError::MagickError`) | Image operations fail |

### Bridge Files in iyou_name_rust

| File | Purpose | Lines |
|:---|:---|:---|
| `src/python_module.rs` | PyO3 FFI bridge — single `render_chart_from_json` function | ~40 |
| `src/lib.rs` | Crate root — conditional `#[cfg(feature = "python")]` compilation | ~25 |
| `verify_bridge.py` | End-to-end bridge test — imports `.so`, renders Gen1/Gen2, validates PNG | 215 |
| `test_json_serialization.py` | JSON round-trip validation — no Rust dependency needed | 173 |

### Open Bridge Items

- [ ] Build `iyou_name_rust` with `maturin build --release` to produce `.whl`
- [ ] Install `.whl` into iyou_name's Python environment
- [ ] Run `verify_bridge.py` to confirm `.so` loads and renders
- [ ] Run `test_json_serialization.py` to confirm JSON contract
- [ ] Create Django integration wrapper (new module or view layer hook)
- [ ] Wire wrapper into `apps/generator/` or `apps/charts/views.py`
- [ ] Decide: replace Python prototypes entirely, or run Rust alongside as optional accelerator?

---

## 3. Chart Generation Failure Vector

> Compiling captured exception types, broken data shapes, and silent
> chart compilation drops across both repos.

### 3.1 Rust Crate — Known Failure Modes

#### `ChartError` Enum (from `src/core/error.rs`)

| Variant | Source Module | Trigger | Severity |
|:---|:---|:---|:---|
| `MagickError` | ImageMagick operations | `set_size`, `new_image`, `draw`, `resize`, `composite`, `get_image_blob`, `get_font_metrics` fail | High — rendering abort |
| `InvalidCoordinate` | `core/coordinate_system.rs` | Bad coordinate values in layout math | Medium — layout corruption |
| `FontMetricsError` | `rendering/text_renderer.rs` | Font measurement failures | Medium — text truncation |
| `CompositionError` | Overlay compositing | Image layer compositing failures | Medium — partial render |
| `InvalidSettings` | `core/ancestor_data.rs`, generators | Wrong generation/ancestor combos, generation not in 1-7 | High — rejected input |
| `EnvironmentNotInitialized` | `lib.rs` | `initialize_magick()` not called before rendering | Critical — all renders fail |

#### Panic Paths (Not caught by `ChartError`)

| Location | Trigger | Impact |
|:---|:---|:---|
| `generators/strategies/radial_specs.rs:64,75` | `get_positions()`, `get_overlay_settings()` on invalid generation | Process abort |
| `generators/strategies/sunbeam_specs.rs:53,63` | Same pattern | Process abort |
| `generators/strategies/radial.rs:125` | `create_previous_strategy()` on invalid previous generation | Process abort |
| `generators/strategies/sunbeam.rs:133` | Same pattern | Process abort |

**Note:** These panics are guarded by upstream validation in `UnifiedChartGenerator` and `AncestorData::validate_for_generation()`, so they should never trigger in normal operation. However, if validation is bypassed or data is malformed, the process aborts instead of returning a clean error.

#### Commented-Out Drawing Operations

| File | Line(s) | Operation | Impact |
|:---|:---|:---|:---|
| `generators/strategies/gen1.rs` | 88 | `draw.translate()` | Translation not applied — layout may be offset |
| `generators/strategies/gen2.rs` | 80-81 | `draw.translate()` | Translation not applied |
| `generators/strategies/gen2.rs` | 115-116 | `draw.rotate()` | Rotation not applied |
| `generators/strategies/gen2.rs` | 151 | `wand.composite()` | Compositing not applied — overlay may be missing |

All marked `// TODO: Fix API change` — indicates a `magick_rust` API version upgrade broke these calls.

#### Test Compilation Issues

| File | Issue | Impact |
|:---|:---|:---|
| `tests/integration/test_basic.rs` | Unclosed brace in `test_gen1_generation()`, duplicate `test_gen2_generation()` names, `mut` on immutable | Won't compile |
| `tests/integration/test_sunbeam.rs` | `as_any()` not defined on `GenerationStrategyTrait` | Won't compile |
| `tests/integration/test_unified_generator.rs` | `is_supported(3) == false` assertion contradicts current code (Gen3-5 are registered) | Wrong assertion |

### 3.2 Python Prototype Generators — Known Failure Modes

| Generator File | Rendering Library | Failure Mode |
|:---|:---|:---|
| `apps/generator/utils/prototype/prototype_image_1generator.py` | `wand.image.Image` (ImageMagick) | ImageMagick not initialized, font not found, canvas overflow |
| `apps/generator/utils/prototype/prototype_image_2generator.py` | `wand.image.Image` | Same family |
| `apps/generator/utils/prototype/prototype_image_3generator.py` | `wand.image.Image` | Same family |
| `apps/generator/utils/prototype/prototype_image_4generator.py` | `wand.image.Image` | Same family |
| `apps/generator/utils/prototype/prototype_image_5generator.py` | `wand.image.Image` | Same family |
| `apps/generator/utils/prototype/prototype_image_6generator.py` | `wand.image.Image` | Same family |
| `apps/generator/utils/prototype/prototype_image_7generator.py` | `wand.image.Image` | Same family |

**Shared infrastructure:**
- `apps/generator/template_mapping.py` — Maps template IDs "1"-"7" to Python module paths
- `apps/generator/utils/simple_buffer_manager.py` — In-memory BytesIO caching

### 3.3 Data Shape Contract (Rust → Python)

The Rust kernel expects three JSON payloads. Any shape mismatch causes `PyValueError`:

**`primary_json` — `PersonData`:**
```json
{
  "name": "string",
  "birth_date": "string (optional)",
  "death_date": "string (optional)",
  "birth_place": "string (optional)",
  "death_place": "string (optional)"
}
```

**`ancestors_json` — `AncestorData`:**
```
Dict mapping generation keys to lists of PersonData.
Key format varies by generation:
  Gen1: {} (empty — single person)
  Gen2: {"father": PersonData, "mother": PersonData}
  Gen3: {"A": PersonData, "B": PersonData, "C": PersonData, "D": PersonData}
  Gen4: {"A1": ..., "A2": ..., "B1": ..., "B2": ..., "C1": ..., "C2": ..., "D1": ..., "D2": ...}
  Gen5: 16+ entries
  Gen6-7: 32+ / 64+ entries
```

**`settings_json` — `ChartSettings`:**
```json
{
  "generation": 1-7,
  "canvas_width": 1950,
  "canvas_height": 1950,
  "background_color": "#FFFFFF",
  "text_color": "#000000",
  ... (additional visual parameters)
}
```

### 3.4 Silent Failure Vectors

| Vector | Description | Detection |
|:---|:---|:---|
| DrawingWand TODOs | Gen1/Gen2 translations and rotations commented out — output renders but with incorrect layout offsets | Visual inspection only |
| Panic paths in specs | Upstream validation should catch, but if bypassed, process aborts with no Python exception | Rust `panic!` → Python `SystemError` or crash |
| Missing `.so` at runtime | `import iyou_chart_kernel` fails with `ModuleNotFoundError` — Django catches and falls back to Python prototypes silently | Check import logs |
| ImageMagick version mismatch | `magick_rust = "0.20.0"` binds to ImageMagick 7.x — system may have 6.x or different quantum depth | `MagickError` at render time |
| JSON shape drift | Django sends GEDCOM-derived JSON that doesn't match Rust `PersonData`/`AncestorData` structs | `PyValueError` with deserialization error message |

---

## 4. Next Steps

- [ ] Audit `config/settings.py` for `SECURE_PROXY_SSL_HEADER` (Rule 1)
- [ ] Audit callback view for `get_backend_kwargs()` override (Rule 3)
- [ ] Build `iyou_name_rust` wheel with `maturin build --release`
- [ ] Install wheel into iyou_name's Python environment
- [ ] Run `verify_bridge.py` end-to-end
- [ ] Run `test_json_serialization.py` for JSON contract validation
- [ ] Fix Rust test compilation issues (test_basic.rs, test_sunbeam.rs, test_unified_generator.rs)
- [ ] Resolve DrawingWand API TODOs in gen1.rs and gen2.rs
- [ ] Decide integration strategy: replacement vs. accelerator
- [ ] Create Django wrapper module for `iyou_chart_kernel.render_chart_from_json()`
- [ ] Wire wrapper into chart generation views
- [ ] End-to-end test: Django → Rust → PNG → browser

---

## 5. Cross-References

| Document | Path | Purpose |
|:---|:---|:---|
| Auth standardization | `docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md` | 4 Uncompromising Rules |
| PKCE audit matrix | `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` | Per-app session contracts |
| iyou_name developer guide | `iyou_name/docs/NAME_DEVELOPER_GUIDE.md` | Planned integration architecture |
| iyou_name_rust README | `iyou_name_rust/README.md` | Crate overview |
| iyou_name_rust Python roadmap | `iyou_name_rust/PYTHON_INTEGRATION_ROADMAP.md` | Step-by-step integration plan |
| iyou_name_rust test matrix | `iyou_name_rust/TEST_MATRIX.md` | Test coverage inventory |
| Master TODO | `omni_social/TODO.md` | Ecosystem-wide tracking |
