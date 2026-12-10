# Code Map

## Major Classes
- `SessionContext`: Stores session metadata like campaign name, transcript file, and date.
- `UpdatePlan`: Contains lists of notes to update, create, timeline updates, and entity facts.
- `CanonicalEntityResolver`: Resolves entities by matching against a vault index using sequence similarity.
- `AIEntityResolver`: Uses an AI model to resolve entities based on prompts and returns resolution actions.
- `AnalysisExtractor`: Extracts structured data from transcript analysis including entities, facts, and review candidates.
- `EntityResolver`: Combines canonical and AI-based entity resolution methods.
- `VaultIndexer`: Builds an index of note files in the vault directory.
- `ContextLoader`: Loads notes from the vault using an index.
- `LMStudioClient`: Handles communication with a local LM Studio API for model inference.
- `ReviewWriter`: Writes review candidate files to a specified directory.
- `NoteUpdater`: Generates updates and proposals for notes using AI models.
- `ReviewReportWriter`: Generates comprehensive review reports and audit logs.

## Major Functions
- `extract_session_date(filename)`: Parses session date from filename in ISO or custom formats.
- `has_entity_facts(update_plan, entity_name)`: Checks if an entity has associated facts in the update plan.
- `extract_json(text)`: Extracts and returns JSON content from a text string.
- `sanitize_filename(text)`: Sanitizes filenames by removing invalid characters.
- `clean_entity_name(name)`: Removes parenthetical descriptions from entity names.
- `get_candidate_notes(entity, vault_index, limit=20)`: Finds candidate notes matching an entity name.
- `find_transcripts(inbox_folder)`: Locates transcript files in the inbox directory.
- `extract_json(text)`: Extracts and returns JSON content from a text string.

## Call Graph
1. `CampaignArchivist.py` starts by reading transcripts from `inbox/`
2. Transcripts are parsed to extract session dates and campaign names
3. Analysis is performed using `AnalysisExtractor` to identify entities and facts
4. Entity resolution occurs via `EntityResolver` (both canonical and AI-based)
5. Update plans are generated based on resolution results
6. Review reports are created using `ReviewReportWriter`
7. Proposals are written to `proposals/` directory
8. Audit logs are maintained in `audit/` subdirectory

## Proposal Workflow
1. Transcript analysis identifies potential entities and facts
2. Entity resolver determines if existing notes need updating or new notes should be created
3. AI model generates update proposals with confidence levels
4. Proposals are written to individual markdown files
5. Review report aggregates all proposal details
6. Audit log tracks resolution decisions and actions

## Review Report Workflow
1. Session date and analysis data are collected
2. Update plans are analyzed for new/updated notes
3. Review candidates are identified based on resolution results
4. Relationship candidates are detected
5. AI resolver audit log is compiled
6. All findings are aggregated into a comprehensive markdown report
7. Proposal files are linked in the report
8. Final report is saved with session date in filename

## Entity Resolver Workflow
1. Check if entity exists exactly in vault index
2. If not found, perform canonical matching using sequence similarity
3. If still no match, use AI resolver to analyze and suggest action
4. AI resolution results are validated against existing notes
5. Final decision is made between UPDATE, REVIEW, or CREATE actions
6. Resolution decisions are logged in audit log