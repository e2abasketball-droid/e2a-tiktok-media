# E2A Learn: subscriptions, permissions and licences (architecture proposal)

Status: **[PROPOSAL]** (V004 WS12, 20 Dec 2026). Nothing here is implemented in a backend, no billing provider is connected,
no prices exist. The prototypes that already model parts of it run offline with demo data:
`interactive/learn-coaches/` (teams, groups, roles, white-label themes) and `interactive/learn-product/` (onboarding, plans mock).

## 1. Principles
1. **Entitlements, not plans, gate content.** The app checks "does this account hold entitlement X for resource Y?"; a plan is
   only a bundle of entitlements. Changing the offer never requires touching access code.
2. **Billing is an adapter.** A future billing provider (decision for the owner, not activated) only creates/ends
   *licences*. The platform works fully with licences granted manually (pilots, comped clubs) and no provider at all.
3. **Tenancy = club.** Every club/academy is a tenant with its own theme, members and data. Individual players and coaches
   without a club live in the default `E2A` tenant.
4. **Minors first.** Players can be under 18: parental consent, minimal data, coaches see learning progress only, no messaging
   between adults and minors in the MVP, no public profiles.
5. **Audit everything that changes access** (grants, revocations, role changes, seat moves, exports of player data).
6. Masters stay private: content access is checked server-side and video is streamed with short-lived signed URLs; the
   catalogue never exposes storage paths.

## 2. Entities

```mermaid
erDiagram
    TENANT ||--o{ MEMBERSHIP : has
    TENANT ||--o| THEME : "white-label"
    TENANT ||--o{ TEAM : owns
    TENANT ||--o{ LICENCE : holds
    ACCOUNT ||--o{ MEMBERSHIP : "belongs via"
    ACCOUNT ||--o{ CONSENT : "minors need"
    MEMBERSHIP }o--|| ROLE : has
    TEAM ||--o{ TEAM_MEMBER : has
    TEAM_MEMBER }o--|| MEMBERSHIP : is
    TEAM ||--o{ ASSIGNMENT : receives
    ASSIGNMENT }o--|| CONTENT_ITEM : targets
    LICENCE ||--o{ SEAT : provides
    SEAT }o--o| MEMBERSHIP : "assigned to"
    LICENCE }o--|| PLAN : "instance of"
    PLAN ||--o{ ENTITLEMENT : bundles
    CONTENT_ITEM }o--o{ ENTITLEMENT : "requires one of"
    ACCOUNT ||--o{ PROGRESS : records
    ASSESSMENT ||--o{ RESULT : produces
    RESULT }o--|| ACCOUNT : "of player"
    AUDIT_EVENT }o--|| ACCOUNT : actor
    LICENCE ||--o| BILLING_LINK : "optional, future"
```

| Entity | Key fields | Notes |
|---|---|---|
| `Tenant` | id, kind (`e2a` \| `club` \| `academy` \| `school`), name, status, data_region | `E2A` default tenant for individuals |
| `Theme` | tenant_id, BrandConfig fields (primary, secondary, ink, defence, error, display, body), app_name, crest/logo ref, kit | Same shape as `interactive/learn-coaches/clubs/*.json` and `template/src/lab/brandkit.ts` (branch `claude/project-thread-r27ykq`). `logo` only with written authorisation; otherwise an original crest |
| `Account` | id, display name, birth year (not full date), locale, is_minor (derived) | No address/phone in the MVP |
| `Consent` | account_id, guardian contact (stored encrypted, outside the public repo), scope, granted_at, revoked_at | Required before a minor joins a team |
| `Membership` | account_id, tenant_id, role, status | One account can be a player in one tenant and a coach in another |
| `Team` / `TeamMember` | team_id, tenant_id, name, age group, season; member role (`player` \| `assistant` \| `head_coach`) | Groups = sub-lists inside a team |
| `ContentItem` | id (E2AL-NNN, LQ-…, IQ-…, drill keys), kind (`masterclass`, `lesson_pack`, `iq_scenario`, `assessment`, `drill`), tier tag, status (`REVIEW_REQUIRED`, `APPROVED`) | Only `APPROVED` items can be in a paid entitlement |
| `Plan` | id (`players_free`, `players_plus`, `coach`, `club`), entitlements[], seat rules | Prices live only in the billing adapter (none today) |
| `Entitlement` | id, e.g. `content.sample`, `content.library`, `iq.full`, `coach.tools`, `club.admin`, `club.whitelabel`, `export.session` | Atomic capability |
| `Licence` | id, tenant_id or account_id, plan_id, seats_total, starts_at, ends_at, source (`manual` \| `pilot` \| `billing`), status | The only thing billing ever creates |
| `Seat` | licence_id, kind (`coach` \| `player`), membership_id (nullable) | Club licences = pool of coach + player seats |
| `Assignment`, `Assessment`, `Result`, `Progress` | as in the coaches prototype | Results visible to the player, their team's coaches and club admins only |
| `AuditEvent` | id, at, actor, tenant_id, action, target, before/after (hashed for personal fields) | Append-only |
| `BillingLink` | licence_id, provider, external_ref | **Not created until the owner approves a provider** |

## 3. Roles and permissions

| Capability | Player | Coach (assistant) | Coach (head) | Club admin | E2A staff |
|---|---|---|---|---|---|
| Watch content allowed by entitlements | ✓ | ✓ | ✓ | ✓ | ✓ |
| Own progress and results | ✓ (own) | – | – | – | support only, audited |
| See team progress / results | – | ✓ (own teams) | ✓ (own teams) | ✓ (tenant) | audited |
| Assign lessons, create assessments | – | ✓ | ✓ | ✓ | – |
| Session / season plans | – | ✓ | ✓ | ✓ | – |
| Invite players to a team | – | – | ✓ (needs free seat) | ✓ | – |
| Manage coaches, teams, seats | – | – | – | ✓ | – |
| Edit club theme | – | – | – | ✓ | approve logo authorisation |
| Grant/revoke licences | – | – | – | – | ✓ (manual / pilot) |
| Export player data | own data | – | – | tenant (audited) | on request (audited) |
| Approve content (`REVIEW_REQUIRED` → `APPROVED`) | – | – | – | – | owner / reviewing coach |

Permission check (pseudo):
`allowed(actor, action, resource) = role_allows(actor.membership(resource.tenant).role, action) AND scope_ok(actor, resource) AND entitlement_ok(actor, resource)`.

## 4. Entitlement resolution

```mermaid
flowchart TD
    A[Request: account X opens content item C] --> B{C status APPROVED<br/>or X is staff/reviewer?}
    B -- no --> Z[Deny: not released]
    B -- yes --> D[Collect active licences:<br/>personal + every tenant membership]
    D --> E[Union of plan entitlements<br/>for licences where X holds a seat<br/>or the licence is personal]
    E --> F{C.required ∩ entitlements ≠ ∅?}
    F -- yes --> G[Allow + signed short-lived stream URL]
    F -- no --> H{C in free sample?}
    H -- yes --> G
    H -- no --> I[Show plan info: prototype says 'not available']
    G --> J[Write Progress; AuditEvent only for exports/admin actions]
```

- Club seat semantics: a club licence gives `coach.tools` to members holding a coach seat and `content.library` to members
  holding a player seat. Removing a member frees the seat at once; their personal progress stays with their account.
- A player who leaves a club keeps their account and anything from a personal licence.
- Expiry: licence `ends_at` + grace period (configurable) → entitlements drop; data is kept, not deleted.

## 5. White-label tenancy

```mermaid
flowchart LR
    R[Request host or tenant slug] --> T[Resolve tenant]
    T --> TH[Theme: BrandConfig + app_name + crest]
    TH --> UI[CSS tokens derived at build/runtime<br/>contrast checks ≥ 4.5 like learn-coaches/build.py]
    T --> DATA[(Tenant-scoped data:<br/>teams, results, plans)]
    T --> CAT[Shared E2A catalogue<br/>filtered by entitlements]
```

- One shared content catalogue (E2A owns the content); tenants never copy it. Club-specific material (own drills, notes)
  is stored in the tenant scope.
- Every row of tenant data carries `tenant_id`; queries are scoped by middleware + database row-level security.
- Theme validation reuses the prototype rules: required fields, hex colours, WCAG contrast, crest = self-contained SVG,
  third-party logo only with recorded authorisation (`Theme.logo_authorisation_ref`).
- Custom domains are a later premium feature (needs DNS/TLS work: not part of any MVP, and no domain is bought now).
- E2A appears as a discreet "powered by E2A Learn" credit (`producer_credit`, as in the lab brand files).

## 6. Mapping to a future billing provider (not activated)

```mermaid
sequenceDiagram
    participant Admin as Club admin / player
    participant App as E2A Learn
    participant Adapter as Billing adapter (future)
    participant Prov as Provider (TBD by owner)
    Admin->>App: choose plan (today: prototype shows "not available")
    App->>Adapter: createCheckout(plan_id, tenant/account)  [disabled]
    Adapter->>Prov: provider-specific call  [not implemented]
    Prov-->>Adapter: webhook: subscription active / renewed / cancelled
    Adapter->>App: upsertLicence(source=billing, plan, seats, period)
    App->>App: AuditEvent(licence.granted)
```

| Platform concept | Typical provider concept | Rule |
|---|---|---|
| Plan | product + price | Price only in the provider; platform stores plan_id |
| Licence | subscription | 1 subscription → 1 licence; webhook is the only writer when `source=billing` |
| Seats | subscription quantity | Club admin changes seats → adapter updates quantity |
| Grace period | past-due status | Configurable days before entitlements drop |
| Manual/pilot licence | none | Never touched by the adapter |

The adapter interface (`createCheckout`, `handleWebhook`, `cancel`, `updateSeats`) is the full contract. Until the owner
decides, the adapter is a no-op and licences are granted manually by E2A staff (audited).

## 7. Audit
Append-only `AuditEvent` for: licence grant/revoke/expire, seat assign/free, role change, team invite/remove, consent
grant/revoke, theme change, logo authorisation, data export, content approval. Retention and access to the audit log:
E2A staff and the tenant's club admins (own tenant). Personal fields in `before/after` stored hashed.

## 8. What the prototypes already prove (and what they do not)
| Concept | Prototype evidence | Not proven |
|---|---|---|
| Teams, groups, assignments, assessments, mastery | `interactive/learn-coaches/index.html` (DEMO data, localStorage) | Multi-user, server, real results |
| White-label theme from one file + contrast QC | `interactive/learn-coaches/build.py`, `clubs/*.json` | Per-tenant hosting, authorised logos |
| Onboarding → personal path from real lessons | `interactive/learn-product/index.html` | Accounts, consent |
| Plans as entitlement bundles | `interactive/learn-product/products.json` (`tiers`, all TBD) | Any price, any billing |
| Content status gate | lesson `status` = REVIEW_REQUIRED in `docs/e2a-learn/pilot-resources/out/lessons.json` | Approval workflow |

## 9. Open decisions (owner)
1. Which products launch first (recommendation in `PRODUCTS.md`: Players + IQ as one app, Coaches next).
2. Free sample size and pricing (all TBD). 3. Hosting/video provider. 4. Data region and privacy policy (minors).
5. Billing provider: none until decided. 6. Whether clubs can upload their own drills/videos (storage + moderation cost).
