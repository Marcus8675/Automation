Goal

Normalize entities before resolver processing.

Examples

Brother Veric -> Brother Varric
Brother Verick -> Brother Varric
House Barram -> House Barham

Workflow

Entity
↓
Alias Registry Lookup
↓
EntityResolver
↓
AI Resolver

Success Criteria

Brother Veric and Brother Verick
produce a single canonical entity.

No changes to AI behavior.

No changes to reports.

No changes to proposals.