# ChatBoost AI — preliminary security review

Date: 2 December 2026  
Method: read-only source review of the default branch. No live endpoint testing, exploitation, deployment, or customer data access was performed.

## Findings to fix before any public production launch

### 1. Public AI chat can create unbounded API spend — high priority

File: `app/api/chat/route.ts`

The public POST route calls the configured OpenAI API without a per-IP/session rate limit, daily quota, or request-size cap. A third party could repeatedly call it and consume the owner's API credits. The JSON body can also contain an arbitrarily large `history` array before the route filters and slices it.

**Recommended fix:** enforce a small request-body limit before parsing; cap history length before processing; add durable rate limiting and per-workspace usage quotas at the edge or in a shared store; add provider spend alerts and a kill switch. An in-memory counter alone is not reliable on serverless hosts.

### 2. Public lead capture can be spammed — high priority

File: `app/api/leads/route.ts`

Input lengths are validated, but the public endpoint has no visible rate limit, bot challenge, or durable duplicate/spam control. Automated submissions could fill the lead table and create noise.

**Recommended fix:** add request-size limits, rate limiting, bot/spam controls, deduplication and monitoring. Keep the service-role key server-side as it is now.

### 3. Real-estate enquiry endpoint needs robust abuse controls — high priority

File: `app/api/real-estate/enquiries/route.ts`

The route checks the `content-length` header, but this header may be absent or untrustworthy for some request paths. There is no visible rate limit on the public enquiry endpoint.

**Recommended fix:** enforce a body-size limit while reading/parsing the request, add durable rate limiting and spam controls, and monitor failed/abusive submissions. Keep the current consent check and server-side validation.

### 4. Workspace roles are not enforced for writes — high priority if the schema is deployed

Files: `lib/real-estate-server.ts`, `app/api/real-estate/portal/route.ts`, `supabase/platform-schema.sql`, `supabase/real-estate-mvp.sql`

The session helper returns a membership `role`, and the schema defines owner/admin/manager/agent/viewer. However, the portal POST/PATCH handlers do not check that role, and the row-level security policies allow any workspace member to manage properties and leads. If a viewer account is added, the current policies appear to allow it to write.

**Recommended fix:** define a role-permission matrix; enforce it in every server route and in RLS policies. At minimum, make viewer read-only and limit membership administration to owners/admins. Test with separate owner, agent and viewer accounts before deployment.

### 5. Client-supplied business context is placed in the system prompt — medium priority

File: `app/api/chat/route.ts`

The route accepts `businessName` and `businessContext` directly from the public request and concatenates them into a system-role message. A caller can alter that context and attempt prompt injection or misleading business claims.

**Recommended fix:** load business context from a trusted server-side record selected by an authenticated/validated business identifier. Treat visitor messages and any client-provided text as untrusted user content, not system instructions.

## Positive controls observed

- The Supabase service-role key is referenced only in server-side route/helper files in the files reviewed; the README warns not to expose it.
- The real-estate lead table has no anonymous insert/read RLS policy; public submissions go through a server route.
- Public property reads are restricted to published records in the SQL policy.
- The real-estate enquiry handler requires explicit consent and validates a published property or public workspace key.

## Release decision

**Do not treat this repository as production-ready yet.** The README already notes that billing, rate limiting, abuse controls, security review and other launch work are incomplete. Fix and test the findings above before accepting real customer data or charging customers.

This is a source-code review, not a penetration test, and it does not prove exploitability on a deployed system.
